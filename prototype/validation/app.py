"""Backend API for upload (#86) and validation (#88).

Run from prototype/ with uvicorn validation.app:create_app --factory.
The root opens Upload; /ui-tabs/validation.html opens validation.
Validation fixtures reset at startup. Uploaded PDFs and jobs persist in their
own subfolder. SSO, Snowflake, S3 and extraction use documented demo stand-ins.
"""

from __future__ import annotations

import os
import shutil
import sqlite3
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import checks, fixtures, report_examples as reports
from .workflow import Workflow, workflow_router
from .uploads import UploadService, UploadBodyLimit, upload_router
from .documents import DocumentStore
from .store import (
    DECIDED_STATUSES,
    AlreadyDecided,
    Draft,
    FlagsStillOpen,
    RecordNotFound,
    Store,
    StoreUnavailable,
    ValueChange,
)

PROTOTYPE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = PROTOTYPE_DIR / ".data"
DATA_MARKER = ".page3-prototype-data"   # proves a data folder was made by this app
DB_FILE = "snowflake-standin.sqlite3"
MAX_ID = 2**63 - 1                      # largest SQLite integer
SOURCE_CATEGORY = {"COC": "Certificate of Conformance", "TEST_REPORT": "Test report"}


class DataDirNotSafe(RuntimeError):
    """The data folder holds files this prototype did not create."""


def require_json(request: Request) -> None:
    """Refuse plain form posts, so another website cannot trigger an approval
    or a demo reset from the reviewer's browser (a JSON request from another
    origin needs a CORS preflight, which this app never grants)."""
    media_type = request.headers.get("content-type", "").split(";")[0].strip().lower()
    if media_type != "application/json":
        raise HTTPException(status_code=415, detail="Send JSON (Content-Type: application/json)")


class ValueIn(BaseModel):
    value_id: int
    value: str | None = None   # length and format are checked by checks.py
    unit: str | None = None
    confirm: bool = False      # reviewer checked the value against the PDF


class DraftIn(BaseModel):
    material_code: str | None = None
    lot_number: str | None = None
    values: list[ValueIn] = Field(default_factory=list, max_length=50)
    note: str = Field(default="", max_length=500)


def problem(status: int, code: str, message: str, **extra) -> JSONResponse:
    return JSONResponse(status_code=status, content={"code": code, "message": message, **extra})


def flag_list(values: list[dict]) -> list[dict]:
    return [
        {"value_id": v["value_id"], "property_name": v["property_name"], "flag_reason": v["flag_reason"]}
        for v in values
        if v["flag_reason"]
    ]


def create_app(data_dir: Path | str | None = None, connected: bool | None = None, report_examples: bool = False) -> FastAPI:
    connected = os.environ.get("CONNECTED_DEMO") == "1" if connected is None else connected
    default_dir = PROTOTYPE_DIR / ".connected-data" if connected else DEFAULT_DATA_DIR
    data_dir = Path(data_dir or os.environ.get("VALIDATION_DATA_DIR") or default_dir)
    connected_marker = data_dir / ".connected-workflow"
    if connected and connected_marker.exists() and not (data_dir / DB_FILE).is_file():
        raise DataDirNotSafe("Connected database is missing. This folder was left unchanged; choose a new data directory.")
    if connected_marker.exists() and not connected:
        raise DataDirNotSafe("This is a connected workflow folder. Use CONNECTED_DEMO=1; fixture mode must not erase it.")
    reviewer_id = fixtures.DEMO_REVIEWER_ID  # Edwards SSO is mocked: one fixed reviewer

    app = FastAPI(title="Materials Database - upload and validation prototype")
    app.add_middleware(UploadBodyLimit)
    state: dict = {}

    def reset() -> None:
        """Rebuild the demo database and the PDF folder from the fixtures.

        Files are deleted only from a folder this app created (it holds the
        marker file); any other non-empty folder is refused untouched.
        """
        marker = data_dir / DATA_MARKER
        if data_dir.exists() and any(data_dir.iterdir()) and not marker.is_file():
            raise DataDirNotSafe(
                f"{data_dir} is not empty and was not created by this prototype; "
                "set VALIDATION_DATA_DIR to an empty or new folder"
            )
        if "store" in state:
            state["store"].close()
        db_file = data_dir / DB_FILE
        db_file.unlink(missing_ok=True)
        if (data_dir / "s3").exists():
            shutil.rmtree(data_dir / "s3")
        data_dir.mkdir(parents=True, exist_ok=True)
        marker.write_text("Demo data for the page 3 prototype; rebuilt on every start.\n")
        state["documents"] = DocumentStore(data_dir / "s3")
        state["store"] = Store(db_file)
        if report_examples:
            reports.load(state["store"], state["documents"])
        else:
            fixtures.load(state["store"], state["documents"])

    if connected and (data_dir / DB_FILE).exists():
        if not (data_dir / DATA_MARKER).is_file():
            raise DataDirNotSafe("Connected data folder has no prototype marker; it was left unchanged.")
        state["documents"] = DocumentStore(data_dir / "s3")
        state["store"] = Store(data_dir / DB_FILE)
    else:
        reset()
    if connected:
        connected_marker.write_text("Persistent connected mockup; never reset as validation fixtures.\n")
    app.state.connected = connected
    app.state.data = state  # tests reach the store and documents through this
    app.state.uploads = UploadService(data_dir / "uploads")
    app.include_router(upload_router(app.state.uploads))
    if connected:
        app.state.workflow = Workflow(state["store"], state["documents"], app.state.uploads, report_examples=report_examples)
        app.include_router(workflow_router(app.state.workflow, require_json))

    @app.get("/workflow/report-template")
    def report_template():
        if not report_examples:
            raise HTTPException(404, "Report mock is not enabled.")
        return {"name": "Synthetic tensile report", "specimens": reports.template()}

    @app.get("/demo/mode")
    def demo_mode():
        return {"connected": connected, "report_examples": report_examples, "extraction": "preset report result applied to uploaded PDFs" if report_examples else "synthetic simulation only"}

    def store() -> Store:
        return state["store"]

    def documents() -> DocumentStore:
        return state["documents"]

    def find(record_id: int) -> dict | None:
        if not 1 <= record_id <= MAX_ID:
            return None
        return store().get_record(record_id)

    @app.exception_handler(sqlite3.Error)
    def storage_error(_request: Request, _exc: sqlite3.Error) -> JSONResponse:
        # A read that fails (e.g. the database is locked) is the same storage
        # problem as a failed write: 503, try again.
        return problem(503, "storage_unavailable", "Storage is not available; try again")

    @app.exception_handler(DataDirNotSafe)
    def data_dir_error(_request: Request, exc: DataDirNotSafe) -> JSONResponse:
        return problem(500, "data_dir_not_safe", str(exc))

    @app.exception_handler(RequestValidationError)
    def invalid_request(_request: Request, exc: RequestValidationError) -> JSONResponse:
        # One error shape for the screen: {"code", "message", ...}.
        return problem(422, "invalid_request",
                       "The request was not in the expected format; nothing was saved",
                       details=[{"loc": list(e.get("loc", ())), "msg": e.get("msg", "")}
                                for e in exc.errors()])

    # ------------------------------------------------------------ web UI
    @app.get("/", include_in_schema=False)
    def home() -> RedirectResponse:
        return RedirectResponse("/ui-tabs/upload.html")

    @app.get("/logo.jpeg", include_in_schema=False)
    def logo() -> FileResponse:
        return FileResponse(PROTOTYPE_DIR / "logo.jpeg")

    # ------------------------------------------------------- load a record
    @app.get("/records")
    def list_records() -> list[dict]:
        """Small record picker for the demo; the real queue is page 2."""
        records = store().list_records()
        if report_examples:
            records = [r for r in records if not (reports.context(store(), r['record_id']) or {}).get('source_pending')]
            for r in records:
                r['source_document_id'] = store().source_reference(r['record_id'])['document_id']
        return records

    @app.get("/records/{record_id}")
    def load_record(record_id: int):
        record = find(record_id)
        if record is None:
            return problem(404, "not_found", f"Record {record_id} does not exist")
        fields = record.pop("values")
        body = {
            "record": {k: record[k] for k in (
                "record_id", "review_status", "material_code", "lot_number", "filename",
                "doc_type", "input_type", "vendor", "extracted_at", "approved_by", "approved_at")},
            "fields": fields,
            "open_flags": flag_list(fields),
        }
        if report_examples:
            body["report_context"] = reports.context(store(), record_id)
        if record["review_status"] in DECIDED_STATUSES:
            body.update(read_only=True, source={"available": False, "problem": "not loaded for a decided record"})
            return body
        _, source_problem = documents().verified_get(record["s3_object_key"], record["checksum"])
        body["read_only"] = False
        body["source"] = {
            "available": not source_problem,
            "problem": source_problem,
            "pdf_url": None if source_problem else f"/records/{record_id}/pdf",
        }
        body["stored_copy"] = {"s3_object_key": record["s3_object_key"], "doc_type": record["doc_type"]}
        return body

    @app.get("/records/{record_id}/pdf")
    def source_pdf(record_id: int):
        record = find(record_id)
        if record is None:
            return problem(404, "not_found", f"Record {record_id} does not exist")
        pdf, source_problem = documents().verified_get(record["s3_object_key"], record["checksum"])
        if source_problem:
            return problem(409, "source_unavailable", f"Source PDF {source_problem}")
        return Response(
            content=pdf,
            media_type="application/pdf",
            headers={"Content-Disposition": f'inline; filename="{record["filename"]}"'},
        )

    # ------------------------------------------------------ save a draft
    @app.put("/records/{record_id}/draft")
    def save_draft(record_id: int, draft: DraftIn):
        record = find(record_id)
        if record is None:
            return problem(404, "not_found", f"Record {record_id} does not exist")
        if record["review_status"] in DECIDED_STATUSES:
            return problem(409, "already_decided",
                           f"Record is already {record['review_status']}; nothing was saved")

        # Automatic checks. Any error rejects the whole draft (422, nothing saved).
        errors: dict[str, str] = {}
        if draft.material_code is not None and (msg := checks.check_material_code(draft.material_code)):
            errors["material_code"] = msg
        if draft.lot_number is not None and (msg := checks.check_lot_number(draft.lot_number)):
            errors["lot_number"] = msg
        by_id = {v["value_id"]: v for v in record["values"]}
        changes: list[ValueChange] = []
        seen: set[int] = set()
        for item in draft.values:
            key = f"value:{item.value_id}"
            current = by_id.get(item.value_id)
            if current is None:
                errors[key] = "Not an editable value of this record"
                continue
            if item.value_id in seen:
                errors[key] = "This value is listed twice in the draft"
                continue
            seen.add(item.value_id)
            field = checks.PropertyField(key, current["property_name"], current["standard_unit"])
            if msg := checks.check_property(field, item.value, item.unit):
                errors[key] = msg
                continue
            changes.append(ValueChange(item.value_id, checks.parse_property_value(item.value), item.confirm))
        if errors:
            return problem(422, "check_failed", "Fix the highlighted fields; nothing was saved",
                           errors=errors)

        try:
            result = store().save_draft(
                record_id, reviewer_id,
                Draft(draft.material_code, draft.lot_number, changes, draft.note),
            )
        except AlreadyDecided:
            return problem(409, "already_decided", "Record was decided meanwhile; nothing was saved")
        except RecordNotFound:
            return problem(404, "not_found", f"Record {record_id} does not exist")
        except StoreUnavailable:
            return problem(503, "not_saved", "Draft not saved; the record is unchanged. Try again.")
        return {
            "message": "Draft saved",
            "review_status": record["review_status"],  # a draft never changes it
            "open_flags": result.open_flags,
            "events_recorded": result.events_recorded,
        }

    # ------------------------------------------------- approve the record
    @app.post("/records/{record_id}/approve", dependencies=[Depends(require_json)])
    def approve(record_id: int):
        record = find(record_id)
        if record is None:
            return problem(404, "not_found", f"Record {record_id} does not exist")
        open_flags = flag_list(record["values"])
        _, source_problem = documents().verified_get(record["s3_object_key"], record["checksum"])

        # Same order as the diagram's alt block.
        if record["review_status"] in DECIDED_STATUSES:
            return problem(409, "already_decided", f"Record is already {record['review_status']}")
        if source_problem:
            return problem(409, "source_unavailable",
                           f"Source PDF {source_problem}; the values cannot be checked against it")
        if open_flags:
            return problem(409, "flags_open", "Resolve required flags first", open_flags=open_flags)
        try:
            approved_at = store().approve(record_id, reviewer_id)
        except AlreadyDecided:
            return problem(409, "already_decided", "Record was decided meanwhile")
        except RecordNotFound:
            return problem(404, "not_found", f"Record {record_id} does not exist")
        except FlagsStillOpen:
            return problem(409, "flags_open", "Resolve required flags first",
                           open_flags=flag_list(store().property_values(record_id)))
        except StoreUnavailable:
            return problem(503, "not_approved",
                           "Not approved; the record is still pending or flagged. Try again.")
        return {
            "message": "Approved",
            "review_status": "APPROVED",
            "approved_by": store().user_name(reviewer_id),
            "approved_at": approved_at,
        }

    # ------------------------------------- source traceability (#109)
    @app.get("/records/{record_id}/source")
    def record_source(record_id: int):
        """The source document a record came from: CoC or test report, its S3
        object key and checksum, and whether the stored copy still matches."""
        if find(record_id) is None:
            return problem(404, "not_found", f"Record {record_id} does not exist")
        source = store().source_reference(record_id)
        _, source_problem = documents().verified_get(source["s3_object_key"], source["checksum"])
        source["copy_check"] = source_problem or "ok"
        return source

    # ------------------------------------------------- approved data only
    @app.get("/materials")
    def approved_materials(q: str = "", vendor: str = "", source_type: str = "") -> list[dict]:
        """Filter the shared approved dataset, never pending candidates."""
        result = store().approved_materials()
        return [m for m in result
                if q.strip().casefold() in f"{m['material_code']} {m['lot_number'] or ''}".casefold()
                and vendor.strip().casefold() in (m['source']['vendor'] or '').casefold()
                and source_type.strip().casefold().replace('_', ' ') in
                    (m['source']['doc_type'] + ' ' + ('Certificate of Conformance' if m['source']['doc_type'] == 'COC' else 'Material test report')).casefold().replace('_', ' ')]

    @app.get("/analysis-records")
    def analysis_records():
        names = {"Tensile strength": "strength", "Elongation": "elongation", "Uniform elongation": "elongation"}
        result = []
        for m in store().approved_materials():
            record = store().get_record(m["record_id"])
            properties = {}
            for value in record["values"]:
                if value["property_name"] in names and value["value"] is not None:
                    properties[names[value["property_name"]]] = {"value": float(value["value"]), "raw": value["value"], "unit": value["unit_as_printed"]}
            result.append({"id": str(m["record_id"]), "name": f"{m['material_code']} / {m['lot_number'] or 'no lot'}", "status": "Approved", "date": record["extracted_at"][:10], "properties": properties})
        return result

    @app.get("/materials/{record_id}")
    def material_detail(record_id: int):
        """Detail view of one approved material record (#113): identification,
        mechanical properties, vendor and lot when known, and the source
        document (CoC or test report, S3 object key, checksum). Pending,
        flagged, rejected and unknown records all return the same 404, so
        candidate data is never shown as material data."""
        detail = store().material_detail(record_id) if 1 <= record_id <= MAX_ID else None
        if detail is None:
            return problem(404, "not_found", f"No approved material record {record_id}")
        source = detail["source"]
        source["category"] = SOURCE_CATEGORY[source["doc_type"]]
        _, source_problem = documents().verified_get(source["s3_object_key"], source["checksum"])
        source["copy_check"] = source_problem or "ok"
        source["pdf_url"] = None if source_problem else f"/records/{record_id}/pdf"
        return detail

    # ------------------------------------------- Manager view (mocked auth)
    @app.get("/manager/records/{record_id}/audit-events")
    def audit_events(record_id: int):
        """Review history. Kept for the Manager; not shown on page 3.
        No access control in the prototype (SSO and roles are mocked)."""
        if find(record_id) is None:
            return problem(404, "not_found", f"Record {record_id} does not exist")
        return store().audit_events(record_id)

    # ----------------------------------------------- demo-only controls
    @app.get("/demo/state")
    def demo_state() -> dict:
        return {"fail_next_write": store().fail_next_write}

    @app.post("/demo/reset", dependencies=[Depends(require_json)])
    def demo_reset():
        if connected:
            return problem(409, "persistent_demo", "Reset is disabled for connected data. Use a new VALIDATION_DATA_DIR for a fresh demo.")
        reset()
        return {"message": "Demo data reset"}

    @app.post("/demo/fail-next-write", dependencies=[Depends(require_json)])
    def demo_fail_next_write() -> dict:
        """Make the next draft save or approval fail inside its transaction."""
        store().fail_next_write = True
        return {"message": "The next write will fail and roll back"}

    @app.get("/index.html", include_in_schema=False)
    def upload_page() -> RedirectResponse:
        return RedirectResponse("/ui-tabs/upload.html")

    app.mount("/ui-tabs", StaticFiles(directory=PROTOTYPE_DIR / "ui-tabs", html=True), name="ui-tabs")
    return app
