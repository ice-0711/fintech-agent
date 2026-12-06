"""scripts/fetch_forward_prices.py: FinMind responses become forward_eval.py inputs; checks stop bad data. No network."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import fetch_forward_prices as ffp  # noqa: E402
import forward_eval  # noqa: E402

CAL = [{"date": d} for d in ("2026-10-29", "2026-10-30", "2026-11-02", "2026-11-03", "2026-11-04")]


def bar(day, close, volume=1000):
    return {"date": day, "stock_id": "2330", "open": close - 5, "max": close + 10, "min": close - 10,
            "close": close, "Trading_Volume": volume}


PRICES = {"2330": [bar("2026-10-29", 2300.0), bar("2026-10-30", 2370.0), bar("2026-11-02", 2380.0),
                   bar("2026-11-03", 2390.0, volume=0)]}
MANIFEST = [{"signal_id": "fwd1-2330", "ticker": "2330", "signal_price_date": "2026-10-30", "signal_close": "2370.0"}]


def test_outputs_load_in_forward_eval_and_hashes_match(tmp_path):
    rows, calendar, report = ffp.build(PRICES, CAL, "2026-10-30", "2026-11-04", MANIFEST)
    assert calendar == ["2026-10-30", "2026-11-02", "2026-11-03", "2026-11-04"]  # range only
    assert [r["trade_date"] for r in rows] == ["2026-10-30", "2026-11-02", "2026-11-03"]
    assert report["gaps"] == [{"ticker": "2330", "date": "2026-11-03", "problem": "volume_0"},
                              {"ticker": "2330", "date": "2026-11-04", "problem": "no_row"}]  # recorded, not filled
    raws = [{"dataset": "TaiwanStockPrice", "data_id": "2330", "start": "2026-10-30", "rows": 4, "content": b"{}"}]
    meta = ffp.write(tmp_path, "2026-11-04", rows, calendar, raws, report, "2026-11-05T09:00:00+08:00")
    prices = forward_eval.load_prices(tmp_path / "prices-20261104.csv")
    assert prices[("2330", date(2026, 11, 2))] == {"open": 2375.0, "close": 2380.0, "volume": 1000.0}
    assert forward_eval.load_calendar(tmp_path / "trading-calendar-20261104.csv")[-1] == date(2026, 11, 4)
    for out in meta["outputs"].values():
        assert hashlib.sha256((tmp_path / out["file"]).read_bytes()).hexdigest() == out["sha256"]
    saved = json.loads((tmp_path / "fetch-20261104.json").read_text(encoding="utf-8"))
    assert saved["signal_close_check"][0]["match"] is True and "return" not in json.dumps(saved["outputs"])


def test_a_signal_close_that_differs_from_the_snapshot_stops_before_writing(tmp_path):
    bad = [dict(MANIFEST[0], signal_close="2365.0")]
    with pytest.raises(SystemExit, match="fwd1-2330"):
        ffp.build(PRICES, CAL, "2026-10-30", "2026-11-04", bad)
    assert list(tmp_path.iterdir()) == []


def test_token_goes_only_in_the_header():
    class Resp:
        status_code, content = 200, b'{"status":200,"data":[]}'

        def json(self):
            return {"status": 200, "data": []}

    class HTTP:
        def get(self, url, headers=None, params=None, timeout=None):
            self.call = (url, headers, params)
            return Resp()

    http = HTTP()
    ffp.fetch(http, "TaiwanStockPrice", "2330", "2026-10-30", "2026-12-04", "tok")
    assert http.call[1] == {"Authorization": "Bearer tok"} and "tok" not in json.dumps(http.call[2])
    ffp.fetch(http, "TaiwanStockTradingDate", None, "2026-10-30", "2026-12-04", None)
    assert http.call[1] == {} and "data_id" not in http.call[2]
