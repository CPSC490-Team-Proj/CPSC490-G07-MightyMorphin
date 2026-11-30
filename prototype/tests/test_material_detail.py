"""Tests for the material detail view (#113).

Each test name starts with ``test_dodN_``, where N is the position (1-5) of
the #113 "Definition of done" item it checks:

1. Display material identification and available mechanical properties from approved records.
2. Display vendor/lot when available without failing if optional data is absent.
3. Display source category and AWS/S3 document reference.
4. Exclude pending and flagged extraction values from approved material details.
5. Add checks for populated and missing optional information.

Snowflake is SQLite and S3 is a local folder in the prototype (see README).
"""

from __future__ import annotations

import sqlite3

import pytest
from fastapi.testclient import TestClient

from validation import fixtures
from validation.app import create_app
from validation.documents import checksum

FLAGGED, PENDING, NO_SOURCE, APPROVED, NO_VENDOR = 1, 2, 3, 4, 5
REVIEWER = fixtures.DEMO_REVIEWER_ID


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "data")) as test_client:
        yield test_client


def store(client):
    return client.app.state.data["store"]


def approve(client, record_id):
    response = client.post(f"/records/{record_id}/approve", json={})
    assert response.status_code == 200, response.json()


def detail(client, record_id):
    response = client.get(f"/materials/{record_id}")
    assert response.status_code == 200, response.json()
    return response.json()


# --- DoD 1: identification and mechanical properties ---------------------------

def test_dod1_approved_record_shows_identification_and_properties(client):
    body = detail(client, APPROVED)
    assert body["record_id"] == APPROVED
    assert body["material_code"] == "M-004"
    assert body["properties"] == [
        {"property_name": "Tensile strength", "value": "720", "unit": "MPa"},
        {"property_name": "Elongation", "value": "22", "unit": "%"},
    ]
    assert body["approval"]["approved_by"] == "Demo Reviewer"
    assert body["approval"]["approved_at"] == fixtures.APPROVED_AT


def test_dod1_values_shown_are_the_reviewed_values(client):
    client.put(f"/records/{FLAGGED}/draft", json={"values": [
        {"value_id": 1, "value": "855", "confirm": True}, {"value_id": 2, "value": "18"}]})
    approve(client, FLAGGED)
    values = {p["property_name"]: p["value"] for p in detail(client, FLAGGED)["properties"]}
    assert values == {"Tensile strength": "855", "Elongation": "18"}


def test_dod1_property_without_a_value_is_left_out(client):
    # Only "available" properties are shown: an approved record whose
    # extraction reported no value for a property does not show it as 0.
    document_id = store(client).add_source_document(
        filename="extra.pdf", doc_type="COC", input_type="DIGITAL",
        s3_object_key="source-documents/9001-extra.pdf", checksum="sha256:0",
        uploaded_by=REVIEWER, vendor=None)
    record_id = store(client).add_extracted_record(
        document_id, "M-900", None,
        [("Tensile strength", "700", 0.95, None), ("Elongation", None, 0.9, None)])
    store(client).approve(record_id, REVIEWER)
    names = [p["property_name"] for p in store(client).material_detail(record_id)["properties"]]
    assert names == ["Tensile strength"]


# --- DoD 2: vendor and lot when available ---------------------------------------

def test_dod2_vendor_and_lot_shown_when_recorded(client):
    body = detail(client, APPROVED)
    assert body["vendor"] == "Example Vendor B"
    assert body["lot_number"] == "L-412"


def test_dod2_missing_vendor_and_lot_do_not_fail(client):
    approve(client, NO_VENDOR)
    body = detail(client, NO_VENDOR)
    assert body["vendor"] is None
    assert body["lot_number"] is None
    assert body["material_code"] == "M-005"
    assert body["properties"] == [{"property_name": "Yield strength", "value": "505", "unit": "MPa"}]


def test_dod2_approved_list_handles_missing_vendor_and_lot(client):
    approve(client, NO_VENDOR)
    items = {m["record_id"]: m for m in client.get("/materials").json()}
    assert items[NO_VENDOR]["lot_number"] is None
    assert items[NO_VENDOR]["source"]["vendor"] is None


# --- DoD 3: source category and S3 reference ------------------------------------

def test_dod3_coc_source_category_and_s3_reference(client):
    source = detail(client, APPROVED)["source"]
    assert source["doc_type"] == "COC"
    assert source["category"] == "Certificate of Conformance"
    assert source["filename"] == "vendor-coc-004.pdf"
    assert source["s3_object_key"] == "source-documents/0004-vendor-coc-004.pdf"
    assert source["checksum"].startswith("sha256:")
    assert source["copy_check"] == "ok"
    assert source["pdf_url"] == f"/records/{APPROVED}/pdf"


def test_dod3_test_report_source_category(client):
    approve(client, PENDING)
    source = detail(client, PENDING)["source"]
    assert source["doc_type"] == "TEST_REPORT"
    assert source["category"] == "Test report"
    assert source["s3_object_key"] == "source-documents/0002-vendor-test-report-002.pdf"


def test_dod3_reference_matches_the_stored_source(client):
    source = detail(client, APPROVED)["source"]
    stored = store(client).source_reference(APPROVED)
    assert (source["document_id"], source["s3_object_key"], source["checksum"]) == (
        stored["document_id"], stored["s3_object_key"], stored["checksum"])


def test_dod3_missing_or_changed_copy_is_reported_not_hidden(client):
    key = store(client).source_reference(APPROVED)["s3_object_key"]
    client.app.state.data["documents"].put(key, b"%PDF-1.4 replaced")
    source = detail(client, APPROVED)["source"]
    assert source["copy_check"] == "checksum mismatch"
    assert source["pdf_url"] is None
    assert source["s3_object_key"] == key   # the reference itself is still shown


# --- DoD 4: pending and flagged values are excluded ------------------------------

@pytest.mark.parametrize("record_id", [FLAGGED, PENDING, NO_SOURCE, NO_VENDOR])
def test_dod4_pending_and_flagged_records_have_no_detail(client, record_id):
    response = client.get(f"/materials/{record_id}")
    assert response.status_code == 404
    assert response.json()["code"] == "not_found"
    assert store(client).material_detail(record_id) is None


@pytest.mark.parametrize("record_id", [0, 999, 2**63, -1])
def test_dod4_unknown_ids_are_not_found(client, record_id):
    assert client.get(f"/materials/{record_id}").status_code == 404


def test_dod4_a_pending_record_looks_the_same_as_a_missing_one(client):
    # The 404 does not reveal that candidate data exists.
    pending = client.get(f"/materials/{PENDING}").json()
    missing = client.get("/materials/999").json()
    assert pending["code"] == missing["code"] == "not_found"
    assert set(pending) == set(missing)


def test_dod4_draft_values_stay_hidden_until_approval(client):
    client.put(f"/records/{FLAGGED}/draft", json={"values": [
        {"value_id": 1, "value": "855", "confirm": True}, {"value_id": 2, "value": "18"}]})
    assert client.get(f"/materials/{FLAGGED}").status_code == 404
    approve(client, FLAGGED)
    assert client.get(f"/materials/{FLAGGED}").status_code == 200


def test_dod4_failed_approval_shows_nothing(client):
    client.post("/demo/fail-next-write", json={})
    assert client.post(f"/records/{PENDING}/approve", json={}).status_code == 503
    assert client.get(f"/materials/{PENDING}").status_code == 404


def test_dod4_detail_never_contains_review_fields(client):
    body = detail(client, APPROVED)
    for prop in body["properties"]:
        assert set(prop) == {"property_name", "value", "unit"}   # no confidence or flag
    assert "review_status" not in body


# --- DoD 5: populated and missing optional information ---------------------------

def test_dod5_populated_and_missing_optional_information_side_by_side(client):
    approve(client, NO_VENDOR)
    populated = detail(client, APPROVED)
    missing = detail(client, NO_VENDOR)
    assert populated["vendor"] and populated["lot_number"]
    assert missing["vendor"] is None and missing["lot_number"] is None
    # Both still carry the required parts of the view.
    for body in (populated, missing):
        assert body["material_code"] and body["properties"]
        assert body["source"]["s3_object_key"] and body["source"]["category"]


def test_dod5_detail_page_is_served_and_linked_from_page_3(client):
    page = client.get("/ui-tabs/material-detail.html")
    assert page.status_code == 200
    assert 'src="material-detail.js"' in page.text
    script = client.get("/ui-tabs/material-detail.js").text
    assert "Not recorded" in script                  # shown for a missing vendor or lot
    assert "textContent" in script and "innerHTML" not in script
    assert "material-detail.html?id=" in client.get("/ui-tabs/validation.js").text


def test_dod5_new_record_without_optional_data_reaches_the_view(client):
    pdf = fixtures.make_pdf("Extra", ["Material ID: M-901"], ["page two"])
    key = "source-documents/9002-extra.pdf"
    client.app.state.data["documents"].put(key, pdf)
    document_id = store(client).add_source_document(
        filename="extra.pdf", doc_type="TEST_REPORT", input_type="SCANNED",
        s3_object_key=key, checksum=checksum(pdf), uploaded_by=REVIEWER, vendor=None)
    record_id = store(client).add_extracted_record(
        document_id, "M-901", None, [("Tensile strength", "690", 0.97, None)])
    approve(client, record_id)
    body = detail(client, record_id)
    assert (body["vendor"], body["lot_number"]) == (None, None)
    assert body["source"]["copy_check"] == "ok"


# --- Added after review ------------------------------------------------------------

def test_dod4_rejected_record_has_no_detail(client):
    store(client).execute("UPDATE MATERIAL_RECORD SET review_status = 'REJECTED' WHERE record_id = ?",
                          (PENDING,))
    response = client.get(f"/materials/{PENDING}")
    assert response.status_code == 404
    assert response.json()["code"] == "not_found"


def test_dod1_storage_failure_is_503_not_a_crash(client, monkeypatch):
    def locked(*_args, **_kwargs):
        raise sqlite3.OperationalError("database is locked")
    monkeypatch.setattr(store(client), "_query", locked)
    response = client.get(f"/materials/{APPROVED}")
    assert response.status_code == 503
    assert response.json()["code"] == "storage_unavailable"


def test_detail_page_uses_shared_theme_and_navigation(client):
    # #195: every screen loads the shared theme and navigation; this one marks Materials.
    page = client.get("/ui-tabs/material-detail.html").text
    assert "shared/theme.css" in page
    assert "shared/navigation.js" in page
    assert 'data-app-navigation="materials"' in page
    assert 'class="tabs"' not in page
