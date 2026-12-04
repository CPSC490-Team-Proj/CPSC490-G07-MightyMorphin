"""PDF intake: local S3/Snowflake/processing-queue adapters for feature #86.

Only basic text metadata detection occurs here; no property extraction or material approval. Uploads survive validation-demo
resets/restarts in a separate folder; only synthetic PDFs should be submitted.
"""
from __future__ import annotations

from contextlib import closing
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
import hashlib
import re
import sqlite3
from uuid import UUID, uuid4

from fastapi import APIRouter, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import JSONResponse, Response
from pypdf import PdfReader
from starlette.concurrency import run_in_threadpool

from .fixtures import make_pdf

MAX_BYTES = 25_000 * 1024
MAX_FILES = None  # No application batch-count limit.
DOCUMENT_TYPES = {"COC": "Certificate of Conformance", "TEST_REPORT": "Material test report"}
DEMO_USER = "Demo Uploader"


def detect_metadata(data):
    """Read explicit text metadata only; never guess from filename or invent a vendor."""
    try:
        text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(data)).pages)
    except Exception:
        return "AUTO", ""
    vendor = re.search(r"(?im)^\s*(?:vendor|supplier|manufacturer)\s*:\s*([^\r\n]{1,120})", text)
    if re.search(r"certificate\s+of\s+(?:conformance|compliance)|\bCoC\b", text, re.I):
        kind = "COC"
    elif re.search(r"test\s+report|tensile\s+strength|elongation", text, re.I):
        kind = "TEST_REPORT"
    else:
        kind = "AUTO"
    return kind, vendor.group(1).strip() if vendor else ""


class UploadBodyLimit:
    """Bound multipart intake before the parser writes its temporary files."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("path") != "/uploads" or scope.get("method") != "POST":
            return await self.app(scope, receive, send)
        chunks, total = [], 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            total += len(message.get("body", b""))
            if total > MAX_BYTES + 65536:
                return await JSONResponse(status_code=413, content={"detail": "PDF exceeds the 25,000 KB (25,600,000 bytes) upload limit."})(scope, receive, send)
            chunks.append(message)
            if not message.get("more_body"):
                break
        index = 0

        async def replay():
            nonlocal index
            if index < len(chunks):
                message = chunks[index]
                index += 1
                return message
            return await receive()

        return await self.app(scope, replay, send)


def validate_pdf(filename: str, content_type: str, data: bytes) -> None:
    if not filename or len(filename) > 200 or any(ord(c) < 32 or c in '/\\"' for c in filename):
        raise HTTPException(422, "Use a filename of at most 200 characters without path separators or control characters.")
    if not filename.lower().endswith(".pdf") or content_type.lower() not in ("application/pdf", "application/octet-stream", ""):
        raise HTTPException(422, "Only PDF documents are accepted.")
    if not data:
        raise HTTPException(422, "The selected PDF is empty.")
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "PDF exceeds the 25,000 KB (25,600,000 bytes) upload limit.")
    try:
        if not data.startswith(b"%PDF-"):
            raise ValueError("not a PDF")
        reader = PdfReader(BytesIO(data), strict=True)
        if reader.is_encrypted:
            raise HTTPException(422, "Password-protected PDFs are not supported. Choose an unencrypted synthetic PDF.")
        if not len(reader.pages):
            raise ValueError("no pages")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(422, "This PDF is malformed or unreadable. Choose another file.") from exc


class UploadService:
    def __init__(self, folder: Path):
        self.folder = folder
        self.objects = folder / "objects"
        self.objects.mkdir(parents=True, exist_ok=True)
        self.database = folder / "uploads.sqlite3"
        with closing(self.connect()) as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS upload_document (
                    document_id TEXT PRIMARY KEY, request_key TEXT NOT NULL UNIQUE,
                    filename TEXT NOT NULL, document_type TEXT NOT NULL, vendor TEXT NOT NULL,
                    checksum TEXT NOT NULL, size_bytes INTEGER NOT NULL, object_key TEXT NOT NULL,
                    uploader TEXT NOT NULL, created_at TEXT NOT NULL, status TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS processing_job (
                    job_id TEXT PRIMARY KEY,
                    document_id TEXT NOT NULL UNIQUE REFERENCES upload_document(document_id),
                    status TEXT NOT NULL CHECK(status = 'QUEUED')
                );
            """)

    def connect(self):
        db = sqlite3.connect(self.database, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    @staticmethod
    def result(row):
        return dict(row)

    def list(self):
        with closing(self.connect()) as db:
            rows = db.execute("""SELECT d.*, j.job_id, j.status AS job_status
                FROM upload_document d JOIN processing_job j USING(document_id)
                ORDER BY d.created_at DESC, d.document_id""").fetchall()
            return [self.result(row) for row in rows]

    def write_object(self, path: Path, data: bytes):
        with path.open("xb") as out:
            out.write(data)

    def enqueue(self, db, document_id):
        job_id = "job-" + uuid4().hex
        db.execute("INSERT INTO processing_job VALUES (?, ?, 'QUEUED')", (job_id, document_id))
        return job_id

    def submit(self, filename, document_type, vendor, data, request_key, failure="none"):
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        document_id = "doc-" + uuid4().hex
        object_key = document_id + ".pdf"
        path = self.objects / object_key
        try:
            with closing(self.connect()) as db, db:
                db.execute("BEGIN IMMEDIATE")
                existing = db.execute("""SELECT d.*, j.job_id, j.status AS job_status
                    FROM upload_document d JOIN processing_job j USING(document_id)
                    WHERE d.request_key=?""", (request_key,)).fetchone()
                if existing:
                    if (existing["checksum"], existing["filename"], existing["document_type"], existing["vendor"]) != (digest, filename, document_type, vendor):
                        raise HTTPException(409, "This retry reference belongs to different file data. Remove and reselect the file.")
                    return self.result(existing), True
                try:
                    if failure == "storage":
                        raise OSError("simulated storage failure")
                    self.write_object(path, data)
                except OSError as exc:
                    raise HTTPException(503, "PDF storage failed; no processing job was created. Retry this file.") from exc
                created = datetime.now(timezone.utc).isoformat()
                db.execute("INSERT INTO upload_document VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PROCESSING')",
                           (document_id, request_key, filename, document_type, vendor, digest, len(data), object_key, DEMO_USER, created))
                if failure == "handoff":
                    raise HTTPException(503, "Processing handoff failed; this upload was rolled back. Retry this file.")
                job_id = self.enqueue(db, document_id)
                return dict(document_id=document_id, job_id=job_id, job_status="QUEUED", status="PROCESSING",
                            filename=filename, document_type=document_type, vendor=vendor,
                            checksum=digest, size_bytes=len(data), object_key=object_key,
                            uploader=DEMO_USER, created_at=created), False
        except Exception:
            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass  # Preserve the intake error if cleanup is also unavailable.
            raise


def upload_router(service: UploadService) -> APIRouter:
    router = APIRouter()

    @router.get("/uploads/config")
    def configuration():
        return {"max_bytes": MAX_BYTES, "max_files": MAX_FILES, "document_types": DOCUMENT_TYPES,
                "user": DEMO_USER, "processing": "Local demo queue; extraction is not connected."}

    @router.get("/uploads/sample.pdf")
    def sample():
        return Response(make_pdf("Synthetic upload example", ["Vendor: Demo Materials Lab", "Material: DEMO-001", "Tensile strength: 850 MPa", "Elongation: 18 %"], ["Synthetic values for the connected demonstration."]),
                        media_type="application/pdf", headers={"Content-Disposition": 'attachment; filename="synthetic-upload-example.pdf"'})

    @router.get("/uploads")
    def uploaded_documents():
        return service.list()

    @router.post("/uploads")
    async def upload(file: UploadFile = File(...), document_type: str = Form("AUTO"), vendor: str = Form(""),
                     demo_failure: str = Form("none"), idempotency_key: str = Header(..., alias="Idempotency-Key")):
        try:
            idempotency_key = str(UUID(idempotency_key))
        except ValueError as exc:
            raise HTTPException(422, "A valid upload retry reference is required.") from exc
        if document_type not in (*DOCUMENT_TYPES, "AUTO"):
            raise HTTPException(422, "Choose a supported document type for this file.")
        vendor = vendor.strip()
        if len(vendor) > 120 or any(ord(c) < 32 for c in vendor):
            raise HTTPException(422, "Vendor must be at most 120 characters without control characters.")
        if demo_failure not in ("none", "storage", "handoff"):
            raise HTTPException(422, "Unknown demo outcome.")
        try:
            data = await file.read(MAX_BYTES + 1)
        finally:
            await file.close()
        await run_in_threadpool(validate_pdf, file.filename or "", file.content_type or "", data)
        if document_type == "AUTO":
            document_type, vendor = await run_in_threadpool(detect_metadata, data)
        try:
            result, repeated = await run_in_threadpool(service.submit, file.filename, document_type, vendor, data, idempotency_key, demo_failure)
        except (sqlite3.Error, OSError) as exc:
            raise HTTPException(503, "Upload could not be saved or queued. Retry this file.") from exc
        return JSONResponse(status_code=200 if repeated else 201, content={**result, "replayed": repeated})

    return router
