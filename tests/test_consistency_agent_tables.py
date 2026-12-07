"""W12-A: the consistency report puts Agent v1 and Agent v2 versions in separate summary tables (AGENTS.md §2.2)."""

import hashlib
import json
import sys

import pymupdf

sys.path.insert(0, "scripts")
import w10_consistency_check as cc  # noqa: E402


def _version(base, ticker, no, rv):
    pdf = base / f"w10-{ticker}-v{no}-{rv}.pdf"
    doc = pymupdf.open()
    doc.new_page()
    doc.save(pdf)
    rep = {"report_version_id": rv, "ticker": ticker, "version_no": no, "is_latest": True,
           "cutoff_at": "2026-11-13T13:00:00+00:00", "pdf_hash": hashlib.sha256(pdf.read_bytes()).hexdigest()}
    pdf.with_suffix(".json").write_text(json.dumps({"report": rep}), encoding="utf-8")
    (base / f"w10-{ticker}-v{no}-{rv}-web.txt").write_text(rv, encoding="utf-8")


def _run(tmp_path, monkeypatch, extra):
    _version(tmp_path, "2330", 2, "rv-aaa")
    _version(tmp_path, "2454", 1, "rv-bbb")
    http = {rv: {"same_bytes": True, "etag304": 304} for rv in ("rv-aaa", "rv-bbb")}
    (tmp_path / "http.json").write_text(json.dumps(http), encoding="utf-8")
    out = tmp_path / "out.md"
    monkeypatch.setattr(cc, "check", lambda rep, web, pdf: [])
    monkeypatch.setattr(sys, "argv", ["x", "--dir", str(tmp_path), "--http", str(tmp_path / "http.json"), "--out", str(out), *extra])
    cc.main()
    return out.read_text(encoding="utf-8")


def test_agent_labels_split_the_summary_into_one_table_per_agent_version(tmp_path, monkeypatch):
    text = _run(tmp_path, monkeypatch, ["--agent", "rv-aaa=Agent v1", "--agent", "rv-bbb=Agent v2"])
    v1, v2 = text.index("### Agent v1 產出（1 個版本）"), text.index("### Agent v2 產出（1 個版本）")
    assert v1 < text.index("`rv-aaa` | 報告第 2 版（2330） | Agent v1 |") < v2
    assert text.index("`rv-bbb` | 報告第 1 版（2454） | Agent v2 |") > v2
    assert "## 報告第 1 版（2454，Agent v2） `rv-bbb`" in text


def test_without_agent_labels_the_old_single_table_is_kept(tmp_path, monkeypatch):
    text = _run(tmp_path, monkeypatch, [])
    assert "### Agent" not in text
    assert "| `rv-aaa` | 2330 第 2 版 | 是 |" in text
    assert "範圍：Render 上全部 4 個已發布 LIVE 版本（含 2 個舊版）" in text
