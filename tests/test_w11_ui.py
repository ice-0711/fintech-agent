"""W11-A display fixes (UI only; report content, PDFs and the locked files untouched)."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS = (ROOT / "static" / "research.js").read_text(encoding="utf-8")
CSS = (ROOT / "static" / "research.css").read_text(encoding="utf-8")


def test_fixture_rows_say_in_words_that_they_are_test_data():
    assert "不是 Agent 的研究結果" in JS
    assert JS.count("${FIXTURE_NOTE}") == 2  # dashboard card and report detail


def test_long_unbroken_text_wraps_in_report_lists_and_drawer():
    assert "#reportSection li" in CSS and "#drawerBody dd" in CSS and "overflow-wrap: anywhere" in CSS


def test_source_url_note_says_the_snapshot_paragraph_is_what_counts():
    assert "原始網址可能已移動或失效，內容一律以這裡保存的段落與 hash 為準" in JS


def test_unresolved_fragment_reason_no_longer_mentions_obs():
    src = (ROOT / "research_ui" / "report_data.py").read_text(encoding="utf-8")
    assert "例如工具觀察編號 obs-*" not in src and "快照中找不到這個片段，或它在資料截止之後才可得" in src
