"""Feature #86: real HTTP intake/storage with an explicitly simulated processor."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfWriter

from validation.app import create_app
from validation.fixtures import make_pdf
from validation.uploads import MAX_BYTES
from functools import lru_cache
from pypdf.generic import DecodedStreamObject, NameObject


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "demo")) as client:
        yield client


def pdf():
    return make_pdf("Synthetic upload test", ["Material: DEMO-001"], ["Test only"])


@lru_cache(maxsize=4)
def large_pdf(stream_bytes=12 * 1024 * 1024):
    writer = PdfWriter()
    page = writer.add_blank_page(width=100, height=100)
    content = DecodedStreamObject()
    content.set_data(b'q Q\n' * (stream_bytes // 4) + b' ' * (stream_bytes % 4))
    page[NameObject('/Contents')] = writer._add_object(content)
    out = BytesIO(); writer.write(out)
    return out.getvalue()


def send(client, data=None, name="synthetic.pdf", key=None, **metadata):
    values = {"document_type": "COC", "vendor": "Synthetic Vendor", **metadata}
    return client.post("/uploads", files={"file": (name, pdf() if data is None else data, "application/pdf")},
                       data=values, headers={"Idempotency-Key": key or str(uuid4())})


def test_ac1_upload_stores_original_and_returns_processing_references(client):
    before = client.get("/materials").json()
    response = send(client)
    assert response.status_code == 201, response.text
    result = response.json()
    assert result["document_id"].startswith("doc-") and result["job_id"].startswith("job-")
    assert result["status"] == "PROCESSING" and result["job_status"] == "QUEUED"
    assert result["uploader"] == "Demo Uploader" and result["checksum"].startswith("sha256:")
    service = client.app.state.uploads
    assert (service.objects / result["object_key"]).read_bytes() == pdf()
    assert client.get("/uploads").json()[0]["job_id"] == result["job_id"]
    assert client.get("/materials").json() == before  # upload is never approval


def test_ac2_batch_independent_results_keep_type_vendor_and_valid_files(client):
    one = send(client, vendor="")
    invalid = send(client, data=b"not a PDF", name="wrong.pdf")
    two = send(client, name="report.PDF", document_type="TEST_REPORT", vendor=" Demo Lab ")
    assert [one.status_code, invalid.status_code, two.status_code] == [201, 422, 201]
    assert one.json()["vendor"] == ""
    assert two.json()["vendor"] == "Demo Lab" and two.json()["document_type"] == "TEST_REPORT"
    assert len(client.get("/uploads").json()) == 2


@pytest.mark.parametrize("data,name", [(b"", "empty.pdf"), (b"fake", "bad.pdf"),
    (b"%PDF-1.4\ntruncated", "broken.pdf"), (b"fake", "not.pdf.exe"),
    (b"fake", "../escape.pdf"), (b"fake", "folder\\escape.pdf")])
def test_ac3_invalid_files_create_no_objects_or_jobs(client, data, name):
    assert send(client, data=data, name=name).status_code == 422
    assert client.get("/uploads").json() == []
    assert list(client.app.state.uploads.objects.iterdir()) == []


def test_ac3_rejects_encrypted_pdf(client):
    writer = PdfWriter(); writer.add_blank_page(width=100, height=100); writer.encrypt("test-only")
    out = BytesIO(); writer.write(out)
    response = send(client, data=out.getvalue())
    assert response.status_code == 422 and "Password-protected" in response.json()["detail"]


def test_large_pdf_above_former_limit_is_stored_byte_for_byte(client):
    data = large_pdf()
    assert len(data) > 10 * 1024 * 1024
    response = send(client, data=data)
    assert response.status_code == 201, response.text
    result = response.json()
    assert result['size_bytes'] == len(data)
    assert (client.app.state.uploads.objects / result['object_key']).read_bytes() == data


@pytest.mark.parametrize("failure", ["storage", "handoff"])
def test_ac3_failure_rolls_back_and_same_file_can_retry(client, failure):
    key = str(uuid4())
    before = client.get("/materials").json()
    failed = send(client, key=key, demo_failure=failure)
    assert failed.status_code == 503
    assert client.get("/uploads").json() == []
    assert list(client.app.state.uploads.objects.iterdir()) == []
    assert client.get("/materials").json() == before
    retry = send(client, key=key)
    assert retry.status_code == 201 and len(client.get("/uploads").json()) == 1


def test_retry_after_lost_response_returns_original_document_and_job(client):
    key = str(uuid4())
    first = send(client, key=key).json()
    retry = send(client, key=key)
    assert retry.status_code == 200 and retry.json()["replayed"] is True
    assert (retry.json()["document_id"], retry.json()["job_id"]) == (first["document_id"], first["job_id"])
    assert len(client.get("/uploads").json()) == 1
    assert len(list(client.app.state.uploads.objects.iterdir())) == 1
    assert send(client, key=key, vendor="Different Vendor").status_code == 409


def test_concurrent_retries_do_not_duplicate_jobs(client):
    key = str(uuid4())
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda _: send(client, key=key), range(2)))
    assert sorted(r.status_code for r in responses) == [200, 201]
    assert len({r.json()["job_id"] for r in responses}) == 1


@pytest.mark.parametrize("values", [{"document_type": "unknown"}, {"vendor": "x" * 121}, {"demo_failure": "unknown"}])
def test_metadata_is_validated_on_the_server(client, values):
    assert send(client, **values).status_code == 422
    assert not client.get("/uploads").json()


def test_ac5_synthetic_sample_is_a_real_pdf(client):
    response = client.get("/uploads/sample.pdf")
    assert response.status_code == 200 and response.content.startswith(b"%PDF-")
    assert b"SYNTHETIC SAMPLE" in response.content
    assert send(client, data=response.content).status_code == 201


def test_uploads_survive_restart_and_validation_demo_reset(tmp_path):
    folder = tmp_path / "demo"
    with TestClient(create_app(folder)) as client:
        document = send(client).json()
        client.post("/demo/reset", json={}).raise_for_status()
        assert client.get("/uploads").json()[0]["document_id"] == document["document_id"]
    with TestClient(create_app(folder)) as restarted:
        assert restarted.get("/uploads").json()[0]["job_id"] == document["job_id"]
        assert (restarted.app.state.uploads.objects / document["object_key"]).read_bytes() == pdf()


def test_upload_is_the_entry_page_and_exposes_shared_theme(client):
    response = client.get("/", follow_redirects=False)
    assert response.headers["location"] == "/ui-tabs/upload.html"
    assert client.get("/index.html", follow_redirects=False).headers["location"] == "/ui-tabs/upload.html"
    html = client.get("/ui-tabs/upload.html").text
    for text in ('data-app-navigation="upload"', 'shared/theme.css', 'id="files"', 'id="file-rows"', 'id="retry"'):
        assert text in html


def test_configuration_has_25000_kb_per_file_and_no_batch_cap(client):
    config = client.get('/uploads/config').json()
    assert config['max_bytes'] == 25_000 * 1024 and config['max_files'] is None


def test_uploaded_documents_list_is_not_truncated_at_100(client):
    for index in range(101):
        assert send(client, name=f'bulk-{index}.pdf').status_code == 201
    assert len(client.get('/uploads').json()) == 101


def test_partial_blob_write_failure_is_cleaned_up(client, monkeypatch):
    def fail(path, data):
        path.write_bytes(data[:20])
        raise OSError("demo disk failure")
    monkeypatch.setattr(client.app.state.uploads, "write_object", fail)
    assert send(client).status_code == 503
    assert not client.get("/uploads").json()
    assert not list(client.app.state.uploads.objects.iterdir())


def test_actual_queue_database_error_rolls_back_source_metadata_and_blob(client, monkeypatch):
    import sqlite3
    def fail(db, document_id):
        raise sqlite3.OperationalError("demo queue write failure")
    monkeypatch.setattr(client.app.state.uploads, "enqueue", fail)
    assert send(client).status_code == 503
    assert not client.get("/uploads").json()
    assert not list(client.app.state.uploads.objects.iterdir())


def test_spoofed_mime_and_missing_retry_key_are_rejected(client):
    body = {"document_type": "COC"}
    files = {"file": ("synthetic.pdf", pdf(), "text/plain")}
    assert client.post("/uploads", files=files, data=body, headers={"Idempotency-Key": str(uuid4())}).status_code == 422
    files = {"file": ("synthetic.pdf", pdf(), "application/pdf")}
    assert client.post("/uploads", files=files, data=body).status_code == 422
    assert not client.get("/uploads").json()


def test_large_streamed_upload_without_content_length_is_accepted(client):
    data = large_pdf()
    prefix = (b'--demo\r\nContent-Disposition: form-data; name="document_type"\r\n\r\nCOC\r\n'
              b'--demo\r\nContent-Disposition: form-data; name="file"; filename="large.pdf"\r\nContent-Type: application/pdf\r\n\r\n')
    chunks = [prefix, data[:len(data)//2], data[len(data)//2:], b'\r\n--demo--\r\n']
    response = client.post('/uploads', content=iter(chunks), headers={
        'Content-Type':'multipart/form-data; boundary=demo','Idempotency-Key':str(uuid4())})
    assert response.status_code == 201, response.text
    assert response.json()['size_bytes'] == len(data)


def test_exact_25000_kb_pdf_is_accepted(client):
    stream_bytes = MAX_BYTES - 1000
    for _ in range(3):
        data = large_pdf(stream_bytes)
        stream_bytes += MAX_BYTES - len(data)
    assert len(data) == MAX_BYTES
    response = send(client, data=data)
    assert response.status_code == 201, response.text
    assert response.json()['size_bytes'] == MAX_BYTES


def test_one_byte_above_25000_kb_is_rejected_without_storage(client):
    response = send(client, data=b'%PDF-' + b'x' * (MAX_BYTES - 4))
    assert response.status_code == 413
    assert client.get('/uploads').json() == []
    assert list(client.app.state.uploads.objects.iterdir()) == []
