"""W11-A: UI edge cases at 360 / 390 / 1440 px (Playwright, Chromium). UI only: the server's data is untouched;
the test rewrites the JSON the browser receives (page.route), so nothing on disk or in the store changes.

    python scripts/w11_edge_check.py --base http://127.0.0.1:5111 --out ui/v12-edge-check.json --shots design/w11

Cases (each applied to the first real report and to its list card):
  long_name      company name of 60+ characters, plus a 300-character unbroken source URL
  many_sources   14 sources and 14 evidence refs on one claim
  missing_values price, DCF value, quarter numbers and dates set to null
  dead_url       source_url points to an address that no longer exists (the page must keep the saved paragraph)
For each: no horizontal page scroll; no element wider than the viewport outside a scroll box (tables scroll on their
own); no literal "undefined" / "NaN" / "null" on screen; the drawer still shows the saved paragraph; buttons stay clickable.
"""

from __future__ import annotations

import argparse
import copy
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

LONG_NAME = "台灣積體電路製造股份有限公司（超長公司名稱測試：英文名 Taiwan Semiconductor Manufacturing Company Limited）"
LONG_URL = "https://mops.twse.com.tw/mops/web/t05st01?" + "&".join(f"param{i}=value{i}abcdefghij" for i in range(14))
DEAD_URL = "https://example.invalid/this-announcement-was-moved-or-removed"

OVERFLOW_JS = """() => {
  const vw = document.documentElement.clientWidth;
  const out = [];
  const scrollBox = el => { for (let p = el.parentElement; p; p = p.parentElement) {
      const s = getComputedStyle(p); if (/(auto|scroll|hidden)/.test(s.overflowX) && p.scrollWidth > p.clientWidth - 1) return true; }
    return false; };
  for (const el of document.querySelectorAll('body *')) {
    const r = el.getBoundingClientRect();
    if (!r.width || getComputedStyle(el).visibility === 'hidden') continue;
    if (r.right > vw + 1 && !scrollBox(el)) out.push((el.id ? '#' + el.id : el.tagName.toLowerCase()) + '.' + (el.className || '') + ' right=' + Math.round(r.right));
  }
  return {page_scroll_x: document.documentElement.scrollWidth > vw + 1, scroll_width: document.documentElement.scrollWidth,
          viewport: vw, overflowing: out.slice(0, 10)};
}"""


def mutate(report: dict, case: str) -> dict:
    r = copy.deepcopy(report)
    srcs = r["tables"].get("sources") or []
    if case == "long_name":
        r["company"] = LONG_NAME
        for s in srcs:
            s["source_url"] = LONG_URL
    elif case == "many_sources":
        base = srcs[-1]
        extra = []
        for i in range(12):
            s = copy.deepcopy(base)
            s["id"] = f"{base['id']}-copy{i:02d}"
            s["resolved"] = i % 4 != 3  # every 4th one is unresolved, to show the "找不到片段" state too
            extra.append(s)
        r["tables"]["sources"] = srcs + extra
        r["claims"][0]["evidence_refs"] = r["claims"][0]["evidence_refs"] + [s["id"] for s in extra]
        r["claims"][0]["evidence"] = r["claims"][0]["evidence"] + [{"id": s["id"], "exists": s["resolved"]} for s in extra]
    elif case == "missing_values":
        if r["tables"].get("price"):
            r["tables"]["price"]["value"] = None
        r["valuation"].update({"dcf_per_share": None, "gap": None, "status": "not_available",
                               "label": "無法比較", "reason": "缺少可用的收盤價"})
        for q in r["tables"].get("quarters") or []:
            for k in ("eps", "revenue", "free_cash_flow", "net_income", "operating_income"):
                q[k] = None
        for s in srcs:
            s["available_at"] = None
    elif case == "dead_url":
        for s in srcs:
            if s.get("source_url"):
                s["source_url"] = DEAD_URL
    return r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--shots", required=True)
    a = ap.parse_args()
    shots = Path(a.shots)
    shots.mkdir(parents=True, exist_ok=True)
    result: dict = {"cases": {}}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--no-proxy-server"])
        for case in ("baseline", "long_name", "many_sources", "missing_values", "dead_url"):
            result["cases"][case] = {}
            for w in (360, 390, 1440):
                ctx = browser.new_context(viewport={"width": w, "height": 860 if w > 400 else 800},
                                          locale="zh-TW", timezone_id="Asia/Taipei")
                page = ctx.new_page()
                errors: list[str] = []
                posts: list[str] = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on("request", lambda q: posts.append(q.url) if q.method != "GET" else None)

                def on_published(route):  # one-argument handler: Playwright passes (route, request) to two-argument ones
                    resp = route.fetch()
                    d = resp.json()
                    if case == "long_name":
                        for row in d["reports"]:
                            if not row.get("synthetic_fixture"):
                                row["company"] = LONG_NAME
                    route.fulfill(response=resp, json=d)

                def on_report(route):  # one-argument handler: Playwright passes (route, request) to two-argument ones
                    resp = route.fetch()
                    d = resp.json()
                    if case != "baseline" and d.get("report"):
                        d["report"] = mutate(d["report"], case)
                    route.fulfill(response=resp, json=d)

                def on_evidence(route):  # one-argument handler: Playwright passes (route, request) to two-argument ones
                    resp = route.fetch()
                    d = resp.json()
                    ev = d.get("evidence") or {}
                    if case == "long_name" and ev:
                        ev["source_url"] = LONG_URL
                    if case == "dead_url" and ev:
                        ev["source_url"] = DEAD_URL
                    if case == "missing_values" and ev:
                        ev["available_at"] = None
                    route.fulfill(response=resp, json=d)

                page.route("**/api/ui/published", on_published)
                page.route(re.compile(r".*/api/ui/reports/rv-[^/.]+$"), on_report)
                page.route(re.compile(r".*/api/ui/evidence/.*"), on_evidence)
                page.goto(f"{a.base}/research", wait_until="networkidle")
                page.wait_for_selector(".report-card [data-open-report]")
                list_check = page.evaluate(OVERFLOW_JS)
                rv = page.eval_on_selector_all(".report-card", "els => els.map(e => e.dataset.report).filter(r => !r.includes('fixture'))")[0]
                page.click(f'.report-card[data-report="{rv}"] [data-open-report]')
                page.wait_for_selector("#reportPanel .claim")
                page.wait_for_timeout(300)
                report_check = page.evaluate(OVERFLOW_JS)
                text = page.inner_text("#reportPanel")
                bad_words = [b for b in ("undefined", "NaN", "null", "[object Object]") if re.search(rf"\b{re.escape(b)}\b", text)]
                pdf_ok = page.eval_on_selector("#reportPanel a[download]", """el => { el.scrollIntoView({block: 'center'}); const r = el.getBoundingClientRect();
                    const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                    return !!hit && (hit === el || el.contains(hit)); }""") if page.query_selector("#reportPanel a[download]") else None
                if w == 390 or w == 1440:
                    page.screenshot(path=str(shots / f"W11-{case}-report-{w}.png"), full_page=False)
                # open an announcement fragment (has a source URL), not the financial snapshot (which has none)
                ev_sel = '#reportPanel .claim [data-evidence^="ev-"]'
                page.click(ev_sel if page.query_selector(ev_sel) else "#reportPanel .claim [data-evidence]")
                page.wait_for_selector("#drawerBody .quote, #drawerBody .error-box", timeout=15000)
                page.wait_for_timeout(200)
                drawer_text = page.inner_text("#drawerBody")
                drawer_check = page.evaluate(OVERFLOW_JS)
                if w == 390:
                    page.screenshot(path=str(shots / f"W11-{case}-drawer-{w}.png"))
                result["cases"][case][str(w)] = {
                    "list": list_check, "report": report_check, "drawer": drawer_check,
                    "words_on_screen_that_should_not_be": bad_words,
                    "pdf_button_uncovered": pdf_ok,
                    "drawer_has_saved_paragraph": page.query_selector("#drawerBody .quote") is not None,
                    "drawer_says_url_may_be_gone": "原始網址可能已移動或失效" in drawer_text,
                    "na_shown": text.count("NA"),
                    "case_visible": {"long_name": LONG_NAME[:12] in text, "many_sources": text.count("-copy"),
                                     "missing_values": "無法比較" in text, "dead_url": DEAD_URL in drawer_text}.get(case, True),
                    "non_get_requests": posts, "page_errors": errors,
                }
                ctx.close()
        browser.close()
    flat = [(c, w, v) for c, ws in result["cases"].items() for w, v in ws.items()]
    result["summary"] = {
        "runs": len(flat),
        "page_scroll_x": sum(v[k]["page_scroll_x"] for _, _, v in flat for k in ("list", "report", "drawer")),
        "elements_past_viewport": sum(len(v[k]["overflowing"]) for _, _, v in flat for k in ("list", "report", "drawer")),
        "bad_words": sum(len(v["words_on_screen_that_should_not_be"]) for _, _, v in flat),
        "drawer_without_saved_paragraph": sum(not v["drawer_has_saved_paragraph"] for _, _, v in flat),
        "pdf_button_covered": sum(v["pdf_button_uncovered"] is False for _, _, v in flat),
        "non_get_requests": sum(len(v["non_get_requests"]) for _, _, v in flat),
        "page_errors": sum(len(v["page_errors"]) for _, _, v in flat),
    }
    Path(a.out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
