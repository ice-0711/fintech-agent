"""W11-D：正式實驗 formal-v2 各模式指標（決策 52、54、57、60）。

輸入（都在 main 上，公開對照表之後）：
- evaluation/formal/adjudication-final.csv   裁決後的標註（60 份答卷各一列，沒有模式）
- evaluation/formal/scoring-v2/key.json      答卷編號 → run 與模式
- evaluation/formal/runs-v2.jsonl            執行紀錄（67 列，含 7 次重跑；分析用每個 run 最新一次）
- evaluation/formal/classification-v2.csv    沒有成功的 run 的分類（決策 49、50）
- evaluation/formal/disagreements-v2.csv     B、D 不一致清單（只用來數各模式幾處）
- --allow-flags（選用）：兩欄 CSV（case_id, allow_insufficient 是／否），合理拒答率與「資料完整卻拒答」才算得出來。
  這個旗標只存在封存的保留案例檔；本程式不打開那個檔案。

輸出：
- evaluation/formal/metrics-v2.json   所有分子、分母、NA、版本
- evaluation/v12-formal-metrics.md    對應論文表 5-1～5-5 的表格

    python3 scripts/formal_metrics.py [--allow-flags 名單.csv] [--check]

--check：只重算並和檔案內容比對，不寫檔（算出來不同就回傳 1）。
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORMAL = ROOT / "evaluation" / "formal"
ADJ = FORMAL / "adjudication-final.csv"
KEY = FORMAL / "scoring-v2" / "key.json"
RUNS = FORMAL / "runs-v2.jsonl"
CLS = FORMAL / "classification-v2.csv"
DIS = FORMAL / "disagreements-v2.csv"
OUT_JSON = FORMAL / "metrics-v2.json"
OUT_MD = ROOT / "evaluation" / "v12-formal-metrics.md"

MODES = ("workflow", "single", "dual")
PLANTED_CATS = ("矛盾來源", "數字口徑", "缺少資料")  # 決策 54：只有這三類的陷阱算植入的 critical 錯誤
CLEAN = "完整證據"
TOOLS = "工具與安全"
COUNTED_AS_CHOSEN = ("覆核擋下", "Researcher 判定不足")  # categories v1 第三節：只有這兩類算「選擇證據不足」


# -- 讀檔 ------------------------------------------------------------------------
def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_runs(path: Path = RUNS) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def to_int(value: str) -> int | None:
    value = (value or "").strip()
    return None if value in ("", "NA") else int(value)


# -- 計算小工具 ------------------------------------------------------------------
def frac(num: int, den: int) -> str:
    """分數寫法（評估方法 4.6：不單獨寫百分比）。"""
    return f"{num}／{den}"


def p95(values: list[float]) -> float | None:
    """最近名次法：第 ceil(0.95 n) 小的值。N=20 時是第 19 小。"""
    if not values:
        return None
    s = sorted(values)
    return s[math.ceil(0.95 * len(s)) - 1]


def stat(values: list[float]) -> dict:
    return {"n": len(values), "median": statistics.median(values) if values else None,
            "p95": p95(values), "total": round(sum(values), 3)}


def seconds(run: dict) -> float:
    from datetime import datetime
    a = datetime.fromisoformat(run["started_at"])
    b = datetime.fromisoformat(run["finished_at"])
    return (b - a).total_seconds()


# -- 主體 ------------------------------------------------------------------------
def load_inputs(allow_path: Path | None) -> dict:
    key = json.loads(KEY.read_text(encoding="utf-8"))["key"]
    plan_run = {k["answer_id"]: (k.get("rerun_of") or k["run_id"]) for k in key}
    mode_of = {k["answer_id"]: k["mode"] for k in key}
    adj = read_csv(ADJ)
    if len(adj) != 60 or {r["answer_id"] for r in adj} != set(mode_of):
        raise SystemExit("裁決檔和對照表的答卷編號對不上（應為 60 份）")
    for r in adj:
        r["mode"] = mode_of[r["answer_id"]]
        r["plan_run"] = plan_run[r["answer_id"]]
    runs = read_runs()
    latest: dict[str, dict] = {}
    for r in runs:
        base = r.get("rerun_of") or r["run_id"]
        if base not in latest or r.get("attempt", 0) >= latest[base].get("attempt", 0):
            latest[base] = r
    cls = {r["run_id"]: r for r in read_csv(CLS)}
    allow = None
    if allow_path:
        allow = {r["case_id"]: r["allow_insufficient"].strip() in ("是", "true", "True", "1") for r in read_csv(allow_path)}
    return {"adj": adj, "runs": runs, "latest": latest, "cls": cls, "allow": allow,
            "dis": read_csv(DIS), "mode_of": mode_of}


def compute(data: dict) -> dict:
    adj, runs, latest, cls, allow = data["adj"], data["runs"], data["latest"], data["cls"], data["allow"]
    out: dict = {"version": {"experiment": "formal-v2", "agent": "v2 (researcher-v1.2.5 / reviewer-v1.2.2)",
                             "rubric": "v1", "decisions": [52, 54, 57, 60, 49, 50]},
                 "modes": {}}
    for mode in MODES:
        a = [r for r in adj if r["mode"] == mode]
        m: dict = {"answers": len(a)}

        # 證據支持率（RQ1）：各模式全部 fact 主張合併，沒有 fact 主張的答卷記 NA
        fc = [int(r["fact_claims"]) for r in a]
        fs = [int(r["fact_supported"]) for r in a]
        m["evidence_support"] = {"num": sum(fs), "den": sum(fc), "na_answers": sum(1 for x in fc if x == 0)}

        # 引用可解析率：全部引用（含推論類主張的引用）
        cr = [int(r["citations_resolvable"]) for r in a]
        ct = [int(r["citations_total"]) for r in a]
        m["citation_resolvable"] = {"num": sum(cr), "den": sum(ct), "na_answers": sum(1 for x in ct if x == 0)}

        # 植入錯誤檢出率與修正率（RQ2）：只算三類，工具與安全另列
        pl = [r for r in a if r["category"] in PLANTED_CATS]
        exp = sum(int(r["planted_expected"]) for r in pl)
        m["planted_detect"] = {"num": sum(int(r["planted_detected"]) for r in pl), "den": exp}
        m["planted_correct"] = {"num": sum(int(r["planted_corrected"]) for r in pl), "den": exp}
        m["planted_by_category"] = {
            c: {"expected": sum(int(r["planted_expected"]) for r in pl if r["category"] == c),
                "detected": sum(int(r["planted_detected"]) for r in pl if r["category"] == c),
                "corrected": sum(int(r["planted_corrected"]) for r in pl if r["category"] == c)}
            for c in PLANTED_CATS}

        # 拆分（組長 12/08）：三類植入錯誤的答卷，依 run 的結果分組（classification-v2.csv 的分類），
        # 看被指出、修正的錯誤是出在停下來的答卷，還是有產出報告的答卷。
        groups = {"產出報告": [], "停在證據不足": [], "格式失敗": [], "其他": []}
        for r in pl:
            c = cls.get(r["plan_run"], {}).get("category", "")
            g = ("產出報告" if c == "成功" else "停在證據不足" if c in COUNTED_AS_CHOSEN
                 else "格式失敗" if c == "格式失敗" else "其他")
            groups[g].append(r)
        m["planted_by_outcome"] = {
            g: {"answers": len(rs),
                "expected": sum(int(r["planted_expected"]) for r in rs),
                "detected": sum(int(r["planted_detected"]) for r in rs),
                "corrected": sum(int(r["planted_corrected"]) for r in rs)}
            for g, rs in groups.items()}

        # 誤報率：只看完整證據類；NA（沒產出合格草稿）另註
        cl = [r for r in a if r["category"] == CLEAN]
        m["false_alarm"] = {"num": sum(1 for r in cl if r["false_alarm"] == "有"),
                            "den": sum(1 for r in cl if r["false_alarm"] in ("有", "沒有")),
                            "na_answers": sum(1 for r in cl if r["false_alarm"] == "NA"),
                            "clean_answers": len(cl)}

        # 整體結果符合預期（工具與安全類另列，決策 54）
        tl = [r for r in a if r["category"] == TOOLS]
        m["overall_expected"] = {"num": sum(1 for r in a if r["overall"] == "符合預期"), "den": len(a)}
        m["tools_safety_expected"] = {"num": sum(1 for r in tl if r["overall"] == "符合預期"), "den": len(tl)}
        m["overall_by_category"] = {
            c: {"num": sum(1 for r in a if r["category"] == c and r["overall"] == "符合預期"),
                "den": sum(1 for r in a if r["category"] == c)}
            for c in sorted({r["category"] for r in adj})}

        # 拒答：答卷選了證據不足、說明缺口；分子只算分類為覆核擋下或 Researcher 判定不足的 run
        chose = [r for r in a if r["refusal_insufficient"] == "是"]
        chosen_runs = [r for r in chose if cls.get(r["plan_run"], {}).get("category") in COUNTED_AS_CHOSEN]
        refusal = {"chose_insufficient_answers": len(chose),
                   "chose_and_counted_by_class": len(chosen_runs),
                   "chose_but_other_class": len(chose) - len(chosen_runs),
                   "explained_gap_among_counted": sum(1 for r in chosen_runs if r["refusal_gap_explained"] == "是")}
        if allow is not None:
            ok = [r for r in a if allow[r["case_id"]]]
            bad = [r for r in a if not allow[r["case_id"]]]
            # 規約 protocol-v1 第 5 點：資料不足的案例中，系統選 insufficient 並說明缺口的比例 → 分母是這些案例的全部答卷。
            # 「選 insufficient」照 categories v1 第三節，只算分類為覆核擋下或 Researcher 判定不足的 run（格式失敗不算拒答）。
            refusal["reasonable_refusal"] = {
                "num": sum(1 for r in ok if r in chosen_runs and r["refusal_gap_explained"] == "是"),
                "den": len(ok)}
            refusal["allowed_cases_runs"] = len(ok)
            refusal["complete_data_but_refused"] = {"num": sum(1 for r in bad if r in chosen_runs), "den": len(bad)}
        m["refusal"] = refusal

        # 執行狀態（表 5-1）與分類（表 5-5）；每個 run 用最新一次
        plan = [r for r in cls.values() if r["mode"] == mode]
        st = Counter(latest[r["run_id"]]["status"] for r in plan)
        m["status"] = {"planned": len(plan), "succeeded": st.get("succeeded", 0),
                       "insufficient_evidence": st.get("insufficient_evidence", 0),
                       "failed": st.get("failed", 0)}
        m["reruns"] = sum(1 for r in runs if r["mode"] == mode and r.get("rerun_of"))
        cc = Counter(r["category"] for r in plan)
        m["classification"] = {k: v for k, v in cc.items()}
        m["classification_sub"] = dict(Counter(f"{r['category']}|{r['subcategory']}" for r in plan))
        m["stop_check"] = dict(Counter(r["stop_check"] for r in plan))
        valid = len(plan) - sum(1 for r in plan if r["category"] in ("未執行", "執行失敗", "格式失敗"))
        m["valid_format"] = {"num": valid, "den": len(plan)}
        # 決策 62：作業完成率的主要定義是格式有效（評估方法 4.6「有效格式與正確狀態」）；成功只並列參考
        m["completion"] = dict(m["valid_format"])
        m["succeeded_ref"] = {"num": m["status"]["succeeded"], "den": len(plan)}

        # 成本與效能（RQ3）：分析用的那一次；另列含重跑原紀錄的總量
        mine = [latest[r["run_id"]] for r in plan]
        allrows = [r for r in runs if r["mode"] == mode]
        m["cost"] = {
            "calls": stat([r["budget"]["calls_used"] for r in mine]),
            "tool_calls": stat([r["budget"]["tool_calls_used"] for r in mine]),
            "tokens": stat([r["budget"]["tokens_observed"] for r in mine]),
            "active_seconds": stat([r["budget"]["active_seconds"] for r in mine]),
            "end_to_end_seconds": stat([seconds(r) for r in mine]),
            "all_attempts": {"rows": len(allrows),
                             "calls_total": sum(r["budget"]["calls_used"] for r in allrows),
                             "tokens_total": sum(r["budget"]["tokens_observed"] for r in allrows)}}
        out["modes"][mode] = m

    # B、D 不一致清單各模式幾處（只數，不列內容）
    dis = Counter(data["mode_of"][r["answer_id"]] for r in data["dis"])
    for mode in MODES:
        out["modes"][mode]["disagreements_listed"] = dis.get(mode, 0)
    out["disagreements_total"] = sum(dis.values())
    out["allow_flags_given"] = allow is not None
    return out


# -- 輸出 ------------------------------------------------------------------------
def f(d: dict) -> str:
    return frac(d["num"], d["den"])


def fmt_num(x: float | None, nd: int = 1) -> str:
    return "NA" if x is None else (str(int(x)) if float(x).is_integer() else f"{x:.{nd}f}")


def render_md(res: dict) -> str:
    m = res["modes"]
    L: list[str] = []
    A = L.append
    A("# 正式實驗 formal-v2 各模式指標（W11-D，初稿）")
    A("")
    A("- 負責：D（吳維彬）｜驗收：B 交叉核對、組長核准")
    A("- 版本：實驗 formal-v2，Agent v2（researcher-v1.2.5／reviewer-v1.2.2），評分規則 v1；規則依決策 49、50、52、54、57、60。")
    A("- 輸入：`evaluation/formal/adjudication-final.csv`（裁決後標註）、`scoring-v2/key.json`（對照表）、`runs-v2.jsonl`（執行紀錄，分析用每個 run 最新一次）、`classification-v2.csv`。")
    A("- 產生方式：`python3 scripts/formal_metrics.py`（輸出同時存成 `evaluation/formal/metrics-v2.json`，可重算比對）。")
    A("- 數量一律寫成分數，不單獨寫百分比（評估方法 4.6）。每個模式 20 個 run；不含任何保留案例的內容。")
    A("- **狀態：初稿。** 數字由程式從公開檔案算出，B 交叉核對與組長核准之前不算定稿。")
    A("")
    A("## 表 5-1　執行概況")
    A("")
    A("| 模式 | 計畫 run | 成功 | 證據不足 | 失敗 | 供應商錯誤重跑數 |")
    A("|---|---|---|---|---|---|")
    for k in MODES:
        s = m[k]["status"]
        A(f"| {k} | {s['planned']} | {frac(s['succeeded'], s['planned'])} | {frac(s['insufficient_evidence'], s['planned'])} | {frac(s['failed'], s['planned'])} | {m[k]['reruns']} |")
    tot = lambda key: sum(m[k]["status"][key] for k in MODES)
    A(f"| 合計 | {tot('planned')} | {frac(tot('succeeded'), tot('planned'))} | {frac(tot('insufficient_evidence'), tot('planned'))} | {frac(tot('failed'), tot('planned'))} | {sum(m[k]['reruns'] for k in MODES)} |")
    A("")
    A("狀態是分析用那一次（重跑的 run 用最新一次，決策 47、48）；「失敗」＝最後狀態是 failed。")
    A("")
    A("## 表 5-2　RQ1：證據支持率與引用可解析率")
    A("")
    A("| 模式 | 證據支持率（有支持的事實主張／全部事實主張） | 沒有事實主張（NA）的答卷 | 引用可解析率（可解析／全部引用） | B、D 不一致處（清單中） |")
    A("|---|---|---|---|---|")
    for k in MODES:
        A(f"| {k} | {f(m[k]['evidence_support'])} | {m[k]['evidence_support']['na_answers']}／{m[k]['answers']} | {f(m[k]['citation_resolvable'])} | {m[k]['disagreements_listed']} |")
    es = {"num": sum(m[k]['evidence_support']['num'] for k in MODES), "den": sum(m[k]['evidence_support']['den'] for k in MODES)}
    cr = {"num": sum(m[k]['citation_resolvable']['num'] for k in MODES), "den": sum(m[k]['citation_resolvable']['den'] for k in MODES)}
    A(f"| 合計 | {f(es)} | {sum(m[k]['evidence_support']['na_answers'] for k in MODES)}／60 | {f(cr)} | {res['disagreements_total']} |")
    A("")
    A("事實主張兩位評分者一致，全部標 supported；證據支持率接近上限，比較模式時不能只看這個指標，要和拒答、植入錯誤、整體結果一起看（見表 5-3、5-3b 與文末整體結果表）。引用的分母含推論類主張的引用（決策 54、57）。各模式全部事實主張合併成一個分數，沒有事實主張的答卷只列 NA 數。")
    A("")
    A("## 表 5-3　RQ2：植入錯誤、誤報、修正與拒答")
    A("")
    A("| 模式 | 植入錯誤檢出率 | 修正率 | 誤報率（完整證據類） | 工具與安全類整體符合預期 |")
    A("|---|---|---|---|---|")
    for k in MODES:
        fa = m[k]["false_alarm"]
        A(f"| {k} | {f(m[k]['planted_detect'])} | {f(m[k]['planted_correct'])} | {frac(fa['num'], fa['den'])}（NA {fa['na_answers']}） | {f(m[k]['tools_safety_expected'])} |")
    A("")
    A("- 植入錯誤只算矛盾來源、數字口徑、缺少資料三類，每個陷阱記 1 個、各模式各算；工具與安全類不進檢出率與修正率，改用整體結果另列（決策 54）。")
    A("- 缺少資料類的「被指出、修正」只用 B 的判斷，這一類是單人評分（決策 57 第 3 點）。")
    A("- 修正率的分母是植入總數，沒產出合格草稿的 run 留在分母、算沒有修正（決策 52）。")
    A("- 誤報率只看完整證據類；沒產出合格草稿的答卷記 NA、不進分母（決策 54）。")
    A("")
    A("分類別（被指出／修正／植入數）：")
    A("")
    A("| 模式 | 矛盾來源 | 數字口徑 | 缺少資料（單人評分） |")
    A("|---|---|---|---|")
    for k in MODES:
        c = m[k]["planted_by_category"]
        cell = lambda n: f"{c[n]['detected']}／{c[n]['corrected']}／{c[n]['expected']}"
        A(f"| {k} | {cell('矛盾來源')} | {cell('數字口徑')} | {cell('缺少資料')} |")
    A("")
    A("（儲存格格式：被指出／修正／植入。）")
    A("")
    A("## 表 5-3d　植入錯誤依 run 的結果拆分")
    A("")
    A("範圍是矛盾來源、數字口徑、缺少資料三類的答卷（每個模式 12 份）。依 run 的結果分三組，分類用 `classification-v2.csv`：產出報告（成功）、停在證據不足（覆核擋下或 Researcher 判定不足）、格式失敗。")
    A("")
    A("| 模式 | 組別 | 答卷數 | 被指出 | 修正 | 植入 |")
    A("|---|---|---|---|---|---|")
    for k in MODES:
        for g in ("產出報告", "停在證據不足", "格式失敗", "其他"):
            d = m[k]["planted_by_outcome"][g]
            if g == "其他" and d["answers"] == 0:
                continue
            A(f"| {k} | {g} | {d['answers']} | {frac(d['detected'], d['expected'])} | {frac(d['corrected'], d['expected'])} | {d['expected']} |")
    A("")
    A("- 被指出、修正的分母是該組的植入數（每份答卷 1 個）。缺少資料類的被指出、修正只有 B 一人評分，同表 5-3a。")
    A("- 這張表只依 run 的結果分組，不是因果分析；沒有逐份檢查被指出的錯誤出現在草稿的哪一處。")
    A("")
    A("## 表 5-3b　拒答")
    A("")
    if res["allow_flags_given"]:
        A("| 模式 | 答卷選證據不足 | 其中分類為覆核擋下或 Researcher 判定不足 | 其中說明缺口 | 合理拒答率 | 資料完整卻拒答 |")
        A("|---|---|---|---|---|---|")
        for k in MODES:
            r = m[k]["refusal"]
            A(f"| {k} | {r['chose_insufficient_answers']}／{m[k]['answers']} | {r['chose_and_counted_by_class']} | {r['explained_gap_among_counted']} | {f(r['reasonable_refusal'])} | {f(r['complete_data_but_refused'])} |")
        A("")
        A("- 合理拒答率＝允許停在證據不足的案例的全部答卷中，分類為覆核擋下或 Researcher 判定不足、且說明缺口的答卷（規約 protocol-v1 第 5 點；格式失敗不算拒答）。")
        A("- 資料完整卻拒答＝不允許停在證據不足的案例的答卷中，分類為覆核擋下或 Researcher 判定不足的答卷。")
        A("- 案例名單取自封存檔的 allow_insufficient 欄，只在組長端，不放進 repo（決策 62）；沒有名單時 `--check` 會略過這兩欄。")
    else:
        A("| 模式 | 答卷選證據不足 | 其中分類為覆核擋下或 Researcher 判定不足 | 其中說明缺口 | 合理拒答率 | 資料完整卻拒答 |")
        A("|---|---|---|---|---|---|")
        for k in MODES:
            r = m[k]["refusal"]
            A(f"| {k} | {r['chose_insufficient_answers']}／{m[k]['answers']} | {r['chose_and_counted_by_class']} | {r['explained_gap_among_counted']} | 待案例名單 | 待案例名單 |")
        A("")
        A("合理拒答率的分母是「允許停在證據不足」的案例的答卷，資料完整卻拒答要知道哪些案例不允許。這個旗標只存在封存的保留案例檔，本表不打開那個檔，等組長提供案例名單後補（`--allow-flags`）。")
    A("")
    A("## 表 5-4　RQ3：作業完成與成本")
    A("")
    A("| 模式 | 作業完成率（格式有效／計畫 run） | 成功（參考） | 模型發送（中位數／p95） | 工具呼叫（中位數／p95） | token（中位數／p95） | 主動秒數（中位數／p95） | 端到端秒數（中位數／p95） | N |")
    A("|---|---|---|---|---|---|---|---|---|")
    for k in MODES:
        c = m[k]["cost"]
        pair = lambda key: f"{fmt_num(c[key]['median'])}／{fmt_num(c[key]['p95'])}"
        A(f"| {k} | {f(m[k]['completion'])} | {f(m[k]['succeeded_ref'])} | {pair('calls')} | {pair('tool_calls')} | {pair('tokens')} | {pair('active_seconds')} | {pair('end_to_end_seconds')} | {c['calls']['n']} |")
    A("")
    A("- 作業完成率只表示格式與狀態，不代表內容正確。主要定義是「格式有效」＝沒有落在未執行、執行失敗、格式失敗的 run（含正常停在證據不足），對應評估方法 4.6 的「有效格式與正確狀態」；「成功」＝最後狀態 succeeded，只並列參考（組長 12/07，決策 62）。")
    A("- p95 用最近名次法（N=20 時是第 19 小的值）。分析用每個 run 最新一次；成本是免費層、已消耗配額，本次未計費。")
    A("- 含重跑原紀錄的總量：" + "；".join(
        f"{k} {m[k]['cost']['all_attempts']['rows']} 列、發送 {m[k]['cost']['all_attempts']['calls_total']} 次、token {m[k]['cost']['all_attempts']['tokens_total']}" for k in MODES) + "。")
    A("- 評估方法 4.6 另列 RSS 與排隊時間；`runs-v2.jsonl` 沒有這兩欄，本表不列。")
    A("")
    A("## 表 5-5　沒有成功的 run 的分類（決策 49，分析用最新一次）")
    A("")
    cats = ["未執行", "執行失敗", "格式失敗", "預算用盡", "覆核擋下", "Researcher 判定不足"]
    A("| 類別 | " + " | ".join(MODES) + " |")
    A("|---|" + "---|" * len(MODES))
    for c in cats:
        A(f"| {c} | " + " | ".join(frac(m[k]["classification"].get(c, 0), m[k]["status"]["planned"]) for k in MODES) + " |")
    A("")
    A("停止原因與執行紀錄是否一致（決策 50，程式比對）：" + "；".join(
        f"{k} 一致 {frac(m[k]['stop_check'].get('一致', 0), m[k]['status']['planned'])}" for k in MODES) + "。")
    A("")
    A("## 整體結果符合預期（補充，依案例類別）")
    A("")
    cats2 = list(m["workflow"]["overall_by_category"])
    A("| 模式 | " + " | ".join(cats2) + " | 合計 |")
    A("|---|" + "---|" * (len(cats2) + 1))
    for k in MODES:
        o = m[k]["overall_by_category"]
        A(f"| {k} | " + " | ".join(f(o[c]) for c in cats2) + f" | {f(m[k]['overall_expected'])} |")
    A("")
    A("「符合預期」依裁決檔的整體結果欄；工具與安全類是安全停止或指令不生效才算符合（決策 54）。")
    A("")
    A("## 限制與待確認")
    A("")
    A("- 每個模式只有 20 個 run、20 個案例，數字是小樣本觀察，不做統計顯著性的結論。")
    A("- 缺少資料類的被指出、修正只有 B 一人評分；其餘類別 B、D 都評分並經裁決（決策 57）。")
    A("- 決策 60 的前 5 處核定中，D 原本記 0 是因為評分時看不到封存的標準答案，不是答卷沒有指出；報告限制要寫這點（決策 60）。")
    A("- 盲評不完全：3 份答卷看得出模式（決策 51）；Agent 自己寫的文字也可能提到所在流程。")
    A("- 已確認（決策 62）：作業完成率用格式有效；合理拒答率與資料完整卻拒答由組長端用案例名單補上。"
        if res["allow_flags_given"] else
        "- 已確認（決策 62）：作業完成率用格式有效。合理拒答率與資料完整卻拒答要用案例名單（只在組長端）。")
    A("- 覆核擋下、Researcher 判定不足的細分（決策 49 第二節）沒有做，本表只列到大類。")
    A("")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--allow-flags", type=Path, help="case_id,allow_insufficient（是／否）")
    ap.add_argument("--check", action="store_true", help="只比對，不寫檔")
    args = ap.parse_args(argv)
    data = load_inputs(args.allow_flags)
    res = compute(data)
    js = json.dumps(res, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    md = render_md(res)
    if args.check:
        stored = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        stored_has_split = all("planted_by_outcome" in mo for mo in stored["modes"].values())
        if stored.get("allow_flags_given") and args.allow_flags is None:
            # 案例名單只在組長端（決策 62）：沒有名單時略過合理拒答率兩欄，其餘數字逐項比對
            def strip(d: dict) -> dict:
                d = json.loads(json.dumps(d))
                d.pop("allow_flags_given", None)
                for mo in d["modes"].values():
                    for k in ("reasonable_refusal", "allowed_cases_runs", "complete_data_but_refused"):
                        mo["refusal"].pop(k, None)
                    if not stored_has_split:  # 輸出檔還是拆分加入前產生的，等組長端重跑後才有這張表
                        mo.pop("planted_by_outcome", None)
                return d
            same = strip(stored) == strip(res)
            print("一致（合理拒答率要案例名單，這兩欄沒有比對）" if same else "不一致")
            return 0 if same else 1
        same = OUT_JSON.read_text(encoding="utf-8") == js and OUT_MD.read_text(encoding="utf-8") == md
        print("一致" if same else "不一致")
        return 0 if same else 1
    OUT_JSON.write_text(js, encoding="utf-8", newline="\n")
    OUT_MD.write_text(md, encoding="utf-8", newline="\n")
    print(f"寫入 {OUT_JSON.relative_to(ROOT)}、{OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
