import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["SCOPELEDGER_EXPORT_DIR"] = f"{_tmp}/exports"

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)


def make_org(name="Acme Manufacturing"):
    r = client.post("/api/v1/organisations", json={"name": name})
    assert r.status_code == 201, r.text
    return r.json()["id"]


def make_doc(org_id):
    r = client.post("/api/v1/source-documents", json={
        "organisation_id": org_id, "title": "Q1 utility bills", "reference": "s3://evidence/q1-bills.pdf",
    })
    assert r.status_code == 201, r.text
    return r.json()["id"]


def add_point(org_id, value, **kw):
    body = {"organisation_id": org_id, "metric": "scope1_co2e", "value": value,
            "unit": "tCO2e", "period": "2026-Q1"}
    body.update(kw)
    return client.post("/api/v1/data-points", json=body)


def test_healthz():
    assert client.get("/healthz").json() == {"status": "ok"}


def test_provenance_is_required_and_exclusive():
    org = make_org()
    doc = make_doc(org)
    # Neither document nor user-entered label: refused.
    r = add_point(org, 10.0)
    assert r.status_code == 422
    # Both at once: refused.
    r = add_point(org, 10.0, source_document_id=doc, user_entered=True)
    assert r.status_code == 422
    # Document from another organisation: refused.
    other = make_org("Other Co")
    r = add_point(other, 10.0, source_document_id=doc)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "provenance_mismatch"


def test_golden_report_math():
    """Golden dataset (audit 4.19): fixed inputs, expected totals are
    computed here by hand, and imported figures are never merged with
    user-entered ones."""
    org = make_org("Golden Co")
    doc = make_doc(org)
    assert add_point(org, 100.5, source_document_id=doc).status_code == 201
    assert add_point(org, 49.5, source_document_id=doc).status_code == 201
    assert add_point(org, 12.0, user_entered=True).status_code == 201

    r = client.post(f"/api/v1/organisations/{org}/exports")
    assert r.status_code == 201, r.text

    r = client.get(f"/api/v1/organisations/{org}/reports/totals")
    assert r.status_code == 200, r.text
    rows = r.json()["rows"]
    assert len(rows) == 1
    row = rows[0]
    assert row["metric"] == "scope1_co2e" and row["period"] == "2026-Q1"
    assert row["imported_total"] == 150.0 and row["imported_points"] == 2
    assert row["user_entered_total"] == 12.0 and row["user_entered_points"] == 1


def test_report_before_export_is_a_clean_404():
    org = make_org("No Export Co")
    r = client.get(f"/api/v1/organisations/{org}/reports/totals")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "snapshot_not_found"
