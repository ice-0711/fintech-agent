"""Lead only: publish a reviewed forward-batch report (decision 53, 2026-12-02). No LLM call, no Gemini key.

The same two steps the lead side ran by hand on 11/02 and 11/09 (decision log sections 12 and 20), as a script:

1. draft (on the lead's Mac): freeze the reviewed job into a draft report version in the report store
   (REPORT_DB_URL from .env). Drafts are never public. Prints the version and its hash, and writes a local PDF
   preview to tmp/pdfs/ (not uploaded) so the lead reads exactly what will be published.

       .venv/bin/python scripts/lead_publish.py draft --batch 3 --ticker 2454

2. approve (the lead, in their own terminal): asks for the admin password (typed by the lead, not shown, not
   stored), logs in to Render, shows what will be approved, asks y/N, then POST /api/ui/jobs/<job>/approve with
   the hash. Render renders the PDF from the approved JSON, writes it to Storage and reads it back. Afterwards the
   script logs out and checks, as a visitor, that the version is in the public list and that the downloaded PDF's
   sha256 equals pdf_hash.

       .venv/bin/python scripts/lead_publish.py approve --job <job_id> --rv <rv-…> --hash <report_hash>
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

BASE = "https://fintech-agent-di0z.onrender.com"


def forward_job(batch: int, ticker: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """The batch's job for this ticker, from the lead's local job database."""
    from agents.store import JobStore  # noqa: PLC0415

    rep = json.loads((ROOT / "research" / f"forward-batch-{batch}-reports.json").read_text(encoding="utf-8"))
    row = next((r for r in rep["reports"] if r["ticker"] == ticker), None)
    if row is None:
        raise SystemExit(f"第 {batch} 批沒有 {ticker}")
    store = JobStore(ROOT / "tmp" / f"forward_batch{batch}.sqlite3")
    job = store.get_job(row["job_id"])
    if job is None:
        raise SystemExit(f"tmp/forward_batch{batch}.sqlite3 找不到 job {row['job_id']}")
    return job, store.list_events(row["job_id"])


def draft(reports: Any, job: dict[str, Any], events: list[dict[str, Any]], preview_dir: Path,
          renderer: Callable[[dict[str, Any], dict[str, Any]], bytes]) -> dict[str, Any]:
    """Create the draft version (the same content returns the same version) and write a local PDF preview."""
    v = reports.create_version(job, events)
    rep = v["report"]
    data = rep.get("data") or {}
    preview_dir.mkdir(parents=True, exist_ok=True)
    preview = preview_dir / f"preview-{rep['ticker']}-{v['report_version_id']}.pdf"
    preview.write_bytes(renderer(rep, v))
    return {"ticker": rep["ticker"], "job_id": v["job_id"], "report_version_id": v["report_version_id"],
            "version_no": v["version_no"], "status": v["status"], "report_hash": v["report_hash"],
            "run_label": rep.get("run_label"), "cutoff_at": rep["cutoff_at"], "model_id": rep.get("model_id"),
            "prompt_versions": rep.get("prompt_versions"), "claims": len(rep.get("claims") or []),
            "data_quality": (data.get("data_quality") or {}).get("level"),
            "valuation": (data.get("valuation") or {}).get("label"), "preview": str(preview)}


def approve(http: Any, base: str, job_id: str, rv_id: str, report_hash: str,
            ask_password: Callable[[], str], confirm: Callable[[str], bool]) -> dict[str, Any]:
    """Log in as the lead, confirm, approve exactly this hash, log out. Returns the published version links."""
    base = base.rstrip("/")
    http.get(f"{base}/api/ui/session", timeout=120)  # wakes a sleeping Render instance (about 50 s)
    http.post(f"{base}/admin/login", data={"password": ask_password()}, timeout=60)
    if not http.get(f"{base}/api/ui/session", timeout=60).json().get("admin"):
        raise SystemExit("登入失敗（密碼錯誤或伺服器沒有設定 ADMIN_PASSWORD），沒有核准任何東西。")
    try:
        if not confirm(f"核准並發布 {rv_id}（job {job_id}）\n  報告 hash {report_hash}\n確認發布請輸入 y："):
            raise SystemExit("沒有核准，什麼都沒有發布。")
        r = http.post(f"{base}/api/ui/jobs/{job_id}/approve",
                      json={"report_version_id": rv_id, "report_hash": report_hash}, timeout=300)
        body = r.json()
        if r.status_code != 200 or not body.get("ok"):
            raise SystemExit(f"沒有發布：HTTP {r.status_code} {json.dumps(body, ensure_ascii=False)}")
        return body["version"]
    finally:
        http.get(f"{base}/admin/logout", timeout=60)


def check_public(visitor: Any, base: str, version: dict[str, Any]) -> dict[str, Any]:
    """As a visitor (no login): the version is listed and the downloaded PDF hashes to pdf_hash."""
    base = base.rstrip("/")
    listed = [r["report_version_id"] for r in visitor.get(f"{base}/api/ui/published", timeout=60).json()["reports"]]
    pdf = visitor.get(base + version["download_url"], timeout=120).content
    sha = hashlib.sha256(pdf).hexdigest()
    return {"in_public_list": version["report_version_id"] in listed, "pdf_bytes": len(pdf),
            "pdf_sha256": sha, "pdf_hash_matches": sha == version["pdf_hash"]}


def main() -> None:
    ap = argparse.ArgumentParser(description="Lead only: draft on the Mac, then approve on Render.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("draft")
    d.add_argument("--batch", type=int, required=True)
    d.add_argument("--ticker", required=True)
    p = sub.add_parser("approve")
    p.add_argument("--job", required=True)
    p.add_argument("--rv", required=True)
    p.add_argument("--hash", required=True)
    p.add_argument("--base", default=BASE)
    a = ap.parse_args()
    if a.cmd == "draft":
        import agents  # noqa: F401, PLC0415  (loads .env; no value is printed)
        from agents.publication import ReportStore, render_pdf  # noqa: PLC0415
        from research_ui.storage_supabase import storage_from_env  # noqa: PLC0415

        if not os.getenv("REPORT_DB_URL"):
            raise SystemExit("REPORT_DB_URL 沒有設定（.env），無法寫入報告版本庫。")
        job, events = forward_job(a.batch, a.ticker)
        reports = ReportStore(os.environ["REPORT_DB_URL"], storage_from_env(ROOT / "tmp" / "storage"))
        out = draft(reports, job, events, ROOT / "tmp" / "pdfs", render_pdf)
        print(json.dumps(out, ensure_ascii=False, indent=1))
        print("\n下一步（組長在自己的終端機）：\n  .venv/bin/python scripts/lead_publish.py approve "
              f"--job {out['job_id']} --rv {out['report_version_id']} --hash {out['report_hash']}")
        return
    import requests  # noqa: PLC0415

    version = approve(requests.Session(), a.base, a.job, a.rv, a.hash,
                      lambda: getpass.getpass("Render 組長密碼（輸入時不顯示，不會存檔）："),
                      lambda q: input(q).strip().lower() == "y")
    print("已發布：", json.dumps(version, ensure_ascii=False))
    print("訪客端檢查：", json.dumps(check_public(requests.Session(), a.base, version), ensure_ascii=False))


if __name__ == "__main__":
    main()
