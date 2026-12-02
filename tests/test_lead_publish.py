"""scripts/lead_publish.py: draft stays private; approve needs login, a y, and the exact hash. No network."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import lead_publish  # noqa: E402
from agents.publication import LocalStorage, ReportStore, canonical_hash  # noqa: E402
from test_publication import EVENTS, JOB  # noqa: E402

BASE = "https://example.test"


class Resp:
    def __init__(self, status=200, body=None, content=b""):
        self.status_code, self._body, self.content = status, body, content

    def json(self):
        return self._body


class FakeHTTP:
    def __init__(self, login_ok=True, approve=(200, {"ok": True, "version": {"report_version_id": "rv-1"}})):
        self.login_ok, self.approve_resp, self.admin, self.calls = login_ok, approve, False, []

    def get(self, url, **kw):
        self.calls.append(("GET", url, None))
        if url.endswith("/api/ui/session"):
            return Resp(body={"ok": True, "admin": self.admin})
        if url.endswith("/admin/logout"):
            self.admin = False
        return Resp()

    def post(self, url, data=None, json=None, **kw):
        self.calls.append(("POST", url, data if data is not None else json))
        if url.endswith("/admin/login"):
            self.admin = self.login_ok
            return Resp()
        return Resp(*self.approve_resp)

    def approved(self):
        return [c for c in self.calls if c[1].endswith("/approve")]


def test_draft_is_private_and_writes_a_local_preview(tmp_path):
    reports = ReportStore(tmp_path / "r.sqlite3", LocalStorage(tmp_path / "storage"))
    out = lead_publish.draft(reports, JOB, EVENTS, tmp_path / "pdfs", lambda rep, v: b"%PDF-preview")
    v = reports.get(out["report_version_id"])
    assert out["status"] == "draft" and v["status"] == "draft" and out["version_no"] == 1
    assert out["report_hash"] == canonical_hash(v["report"])
    assert Path(out["preview"]).read_bytes() == b"%PDF-preview"
    assert reports.published() == []  # a draft is never public
    again = lead_publish.draft(reports, JOB, EVENTS, tmp_path / "pdfs", lambda rep, v: b"%PDF-preview")
    assert again["report_version_id"] == out["report_version_id"]  # same content, same version


def test_approve_logs_in_confirms_posts_the_hash_and_logs_out():
    http, asked = FakeHTTP(), []
    version = lead_publish.approve(http, BASE, "job-1", "rv-1", "h" * 64, lambda: "pw", lambda q: asked.append(q) or True)
    assert version == {"report_version_id": "rv-1"}
    assert http.approved() == [("POST", f"{BASE}/api/ui/jobs/job-1/approve",
                                {"report_version_id": "rv-1", "report_hash": "h" * 64})]
    assert "rv-1" in asked[0] and "h" * 64 in asked[0]
    assert http.calls[-1] == ("GET", f"{BASE}/admin/logout", None)
    assert [c for c in http.calls if "pw" in str(c[2])] == [("POST", f"{BASE}/admin/login", {"password": "pw"})]


def test_no_y_means_nothing_is_approved_and_the_session_is_closed():
    http = FakeHTTP()
    with pytest.raises(SystemExit):
        lead_publish.approve(http, BASE, "job-1", "rv-1", "h", lambda: "pw", lambda q: False)
    assert http.approved() == [] and http.calls[-1][1].endswith("/admin/logout")


def test_wrong_password_stops_before_any_approval():
    http = FakeHTTP(login_ok=False)
    with pytest.raises(SystemExit):
        lead_publish.approve(http, BASE, "job-1", "rv-1", "h", lambda: "pw", lambda q: True)
    assert http.approved() == []


def test_a_refused_approval_is_reported_not_swallowed():
    http = FakeHTTP(approve=(409, {"ok": False, "error": "publication_failed", "message": "hash 與目前版本不符"}))
    with pytest.raises(SystemExit, match="409"):
        lead_publish.approve(http, BASE, "job-1", "rv-1", "old", lambda: "pw", lambda q: True)
    assert http.calls[-1][1].endswith("/admin/logout")


def test_check_public_compares_the_downloaded_pdf_with_pdf_hash():
    pdf = b"%PDF-published"

    class Visitor:
        def get(self, url, **kw):
            if url.endswith("/api/ui/published"):
                return Resp(body={"ok": True, "reports": [{"report_version_id": "rv-1"}]})
            return Resp(content=pdf)

    version = {"report_version_id": "rv-1", "download_url": "/api/ui/reports/rv-1/download",
               "pdf_hash": hashlib.sha256(pdf).hexdigest()}
    assert lead_publish.check_public(Visitor(), BASE, version) == {
        "in_public_list": True, "pdf_bytes": len(pdf), "pdf_sha256": version["pdf_hash"], "pdf_hash_matches": True}
    assert lead_publish.check_public(Visitor(), BASE, dict(version, pdf_hash="x"))["pdf_hash_matches"] is False
