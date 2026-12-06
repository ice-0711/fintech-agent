"""前瞻報酬用的股價與交易日曆（組長端抓，給 D 的 scripts/forward_eval.py；決策 58，2026-12-06）。

    .venv/bin/python scripts/fetch_forward_prices.py --end 2026-12-04

- 來源與口徑跟前瞻快照相同：FinMind API v4 的 TaiwanStockPrice（未還原價）與 TaiwanStockTradingDate
  （實際交易日）。不是從證交所網站下載（決策 55）。
- 股票：2330、2317、2454（前瞻 9 份報告的研究標的）；期間從 2026-10-30（第 1 批截止日）到 --end。
  --end 要明確指定（不讀系統日期）：同樣的回應一定寫出同樣的 CSV。
- 核對：9 個訊號日的收盤價要跟 evaluation/v12-forward-manifest.csv 的 signal_close（前瞻快照當時抓的）
  完全相同，不符就中止、不寫檔。交易日曆上某檔沒有價格或成交量為 0，記在 gaps，不補值。
- 輸出在 evaluation/forward/（Agent 讀不到；forward_eval.py 也不准把價格放進 data/forward）：
    prices-<end>.csv            ticker,trade_date,open,high,low,close,volume  → forward_eval.py --prices
    trading-calendar-<end>.csv  date                                          → forward_eval.py --calendar
    raw/<dataset>_<id>_<sha12>.json   FinMind 原始回應
    fetch-<end>.json            參數、抓取時間、筆數、原始回應與輸出檔的 sha256、核對結果
- 本程式不算報酬：1／5／20 日報酬由 D 用 forward_eval.py 算（AGENTS.md 第二節第 1 點）。
- FINMIND_TOKEN 只有環境變數裡已經有才帶（放在 header）；沒有也能抓（額度較低）。不讀 .env、不印出。
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evaluation" / "forward"
MANIFEST = ROOT / "evaluation" / "v12-forward-manifest.csv"
API = "https://api.finmindtrade.com/api/v4/data"
TZ = timezone(timedelta(hours=8))
TICKERS = ("2330", "2317", "2454")
START = "2026-10-30"
PRICE_FIELDS = ["ticker", "trade_date", "open", "high", "low", "close", "volume"]


def die(msg: str) -> None:
    sys.exit(f"中止：{msg}")


def fetch(http: Any, dataset: str, data_id: str | None, start: str, end: str,
          token: str | None) -> tuple[list[dict], bytes]:
    params = {"dataset": dataset, "start_date": start, "end_date": end}
    if data_id:
        params["data_id"] = data_id
    r = http.get(API, headers={"Authorization": f"Bearer {token}"} if token else {},
                 params=params, timeout=60)
    if r.status_code != 200:
        die(f"HTTP {r.status_code}：{dataset} {data_id or ''}")
    js = r.json()
    if js.get("status") != 200:
        die(f"FinMind 回應異常：{dataset} {data_id or ''} -> {js.get('msg')}")
    return js.get("data") or [], r.content


def build(prices: dict[str, list[dict]], calendar_data: list[dict], start: str, end: str,
          manifest: list[dict]) -> tuple[list[dict], list[str], dict]:
    """FinMind 回應 → 價格列、交易日曆與核對結果。純函式，不連網。"""
    calendar = sorted({d["date"] for d in calendar_data if start <= d.get("date", "") <= end})
    if not calendar:
        die(f"TaiwanStockTradingDate 在 {start}～{end} 沒有交易日")
    rows: list[dict] = []
    for ticker, data in prices.items():
        mine = sorted((d for d in data if start <= d.get("date", "") <= end), key=lambda d: d["date"])
        if not mine:
            die(f"[{ticker}] TaiwanStockPrice 在 {start}～{end} 沒有資料")
        if len({d["date"] for d in mine}) != len(mine):
            die(f"[{ticker}] 交易日重複")
        rows += [{"ticker": ticker, "trade_date": d["date"], "open": d.get("open"), "high": d.get("max"),
                  "low": d.get("min"), "close": d.get("close"), "volume": d.get("Trading_Volume")} for d in mine]
    by_key = {(r["ticker"], r["trade_date"]): r for r in rows}
    gaps = [{"ticker": t, "date": d, "problem": "no_row" if (t, d) not in by_key else "volume_0"}
            for t in prices for d in calendar
            if (t, d) not in by_key or not by_key[(t, d)]["volume"]]
    off_calendar = sorted({r["trade_date"] for r in rows} - set(calendar))
    checks = []
    for m in manifest:
        row = by_key.get((m["ticker"], m["signal_price_date"]))
        fetched = None if row is None else row["close"]
        ok = fetched is not None and float(fetched) == float(m["signal_close"])
        checks.append({"signal_id": m["signal_id"], "date": m["signal_price_date"],
                       "manifest_close": float(m["signal_close"]), "fetched_close": fetched, "match": ok})
        if not ok:
            die(f"{m['signal_id']} {m['signal_price_date']} 收盤價跟前瞻快照不同"
                f"（快照 {m['signal_close']}，這次 {fetched}），沒有寫檔")
    report = {"calendar": {"days": len(calendar), "first": calendar[0], "last": calendar[-1]},
              "price_rows": {t: sum(r["ticker"] == t for r in rows) for t in prices},
              "gaps": gaps, "price_dates_not_in_calendar": off_calendar, "signal_close_check": checks}
    return rows, calendar, report


def _csv_bytes(fields: list[str], rows: list[dict]) -> bytes:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def write(out_dir: Path, end: str, rows: list[dict], calendar: list[str],
          raws: list[dict], report: dict, fetched_at: str) -> dict:
    tag = end.replace("-", "")
    (out_dir / "raw").mkdir(parents=True, exist_ok=True)
    requests_log = []
    for r in raws:
        sha = hashlib.sha256(r["content"]).hexdigest()
        name = f"raw/{r['dataset']}_{r['data_id'] or 'ALL'}_{sha[:12]}.json"
        (out_dir / name).write_bytes(r["content"])
        requests_log.append({"dataset": r["dataset"], "data_id": r["data_id"], "start_date": r["start"],
                             "end_date": end, "rows": r["rows"], "bytes": len(r["content"]),
                             "sha256": sha, "file": name})
    outputs = {}
    for key, name, data in (("prices", f"prices-{tag}.csv", _csv_bytes(PRICE_FIELDS, rows)),
                            ("calendar", f"trading-calendar-{tag}.csv",
                             _csv_bytes(["date"], [{"date": d} for d in calendar]))):
        (out_dir / name).write_bytes(data)
        outputs[key] = {"file": name, "rows": data.count(b"\n") - 1, "sha256": hashlib.sha256(data).hexdigest()}
    meta = {"purpose": "前瞻 1／5／20 日報酬的輸入（D 的 scripts/forward_eval.py --prices／--calendar）",
            "decision": "決策 58（2026-12-06）",
            "source": f"FinMind API v4 {API}；TaiwanStockPrice、TaiwanStockTradingDate（不是證交所網站，見決策 55）",
            "price_basis": "raw_unadjusted（未還原）；high／low 為 FinMind 的 max／min；volume 為 Trading_Volume（股）",
            "tickers": list(dict.fromkeys(r["ticker"] for r in rows)),
            "start": raws[0]["start"] if raws else None, "end": end, "fetched_at": fetched_at,
            "requests": requests_log, "outputs": outputs, **report,
            "not_included": "本檔與 CSV 都不含報酬；報酬由 D 用 forward_eval.py 算"}
    (out_dir / f"fetch-{tag}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n",
                                               encoding="utf-8")
    return meta


def main() -> None:
    ap = argparse.ArgumentParser(description="前瞻報酬用的股價與交易日曆（FinMind，組長端）")
    ap.add_argument("--end", required=True, help="最後一天（含），例如 2026-12-04")
    ap.add_argument("--start", default=START)
    a = ap.parse_args()
    for d in (a.start, a.end):
        date.fromisoformat(d)  # 格式不對就在連網前停
    import requests  # noqa: PLC0415

    http, token = requests.Session(), os.environ.get("FINMIND_TOKEN")
    fetched_at = datetime.now(TZ).isoformat(timespec="seconds")
    prices, raws = {}, []
    for t in TICKERS:
        data, content = fetch(http, "TaiwanStockPrice", t, a.start, a.end, token)
        prices[t] = data
        raws.append({"dataset": "TaiwanStockPrice", "data_id": t, "start": a.start, "rows": len(data),
                     "content": content})
    cal, content = fetch(http, "TaiwanStockTradingDate", None, a.start, a.end, token)
    raws.append({"dataset": "TaiwanStockTradingDate", "data_id": None, "start": a.start, "rows": len(cal),
                 "content": content})
    manifest = list(csv.DictReader(MANIFEST.open(encoding="utf-8-sig")))
    rows, calendar, report = build(prices, cal, a.start, a.end, manifest)
    meta = write(OUT, a.end, rows, calendar, raws, report, fetched_at)
    print(json.dumps({k: meta[k] for k in ("end", "fetched_at", "calendar", "price_rows", "gaps",
                                            "price_dates_not_in_calendar", "outputs")}, ensure_ascii=False, indent=1))
    print("訊號日收盤價核對：", sum(c["match"] for c in meta["signal_close_check"]), "/", len(meta["signal_close_check"]))


if __name__ == "__main__":
    main()
