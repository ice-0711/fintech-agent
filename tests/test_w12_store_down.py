"""W12-A: when the report store cannot be reached, the page says so instead of a bare 500 or an empty-looking list.

Found on Render 12/02: the database answered "tenant/user … not found"; the published list silently showed only the
three FIXTURE rows and every LIVE report / PDF returned an HTML 500.
"""

from __future__ import annotations

import pytest

import research_ui


class DownStore:
    def published_versions(self):
        raise RuntimeError("(ENOTFOUND) tenant/user postgres.example not found")

    def get(self, rv_id):
        raise RuntimeError("(ENOTFOUND) tenant/user postgres.example not found")


@pytest.fixture()
def ui(tmp_path, clock, monkeypatch):
    from test_research_ui import make_app

    app = make_app(tmp_path, clock)
    monkeypatch.setattr(research_ui, "_reports", lambda: DownStore())
    return app.test_client()


def test_list_still_shows_fixture_rows_and_reports_the_store_error(ui):
    body = ui.get("/api/ui/published").get_json()
    assert body["ok"] and body["store_error"].startswith("報告版本庫讀取失敗")
    assert body["reports"] and all(r["synthetic_fixture"] for r in body["reports"])


@pytest.mark.parametrize("path", ["/api/ui/reports/rv-11111111-2222-3333-4444-555555555555",
                                  "/api/ui/reports/rv-11111111-2222-3333-4444-555555555555.pdf",
                                  "/api/ui/reports/rv-11111111-2222-3333-4444-555555555555/download",
                                  "/api/ui/evidence/ev-x?report=rv-11111111-2222-3333-4444-555555555555"])
def test_live_report_pdf_and_drawer_answer_503_with_a_message(ui, path):
    res = ui.get(path)
    assert res.status_code == 503 and res.is_json
    body = res.get_json()
    assert body["error"] == "report_store_unavailable" and "沒有被撤下" in body["message"]
    assert "ENOTFOUND" in body["detail"]


def test_page_shows_the_store_error_above_the_list():
    from pathlib import Path

    js = (Path(__file__).resolve().parents[1] / "static" / "research.js").read_text(encoding="utf-8")
    assert "published.store_error ?" in js and "報告沒有被撤下" in js


def test_fixture_pdf_stays_404_while_the_store_is_down(ui):
    assert ui.get("/api/ui/reports/rv-fixture-2454-0002.pdf").status_code == 404
    assert ui.get("/api/ui/reports/rv-fixture-2454-0002/download").status_code == 404
