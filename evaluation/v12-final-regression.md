# V1.2 最終回歸結果（W12-D，初稿 v0.2）

- 負責：D（吳維彬）｜驗收：B（交叉評分）、組長核准結論
- 執行日：2026-12-04 初稿、2026-12-06 更新（台北）｜狀態：**初稿；第 1 項（原始紀錄重算）已做（12/07），待組長對數**
- 規則：只寫實際跑過的；沒跑的寫「未執行」並說明原因。

## 一、跑的是哪一版

| 項目 | 內容 |
|---|---|
| 程式版本 | `kk1030-bit/fintech-agent` main。12/04 初稿跑的是 `a5aa733`；12/06 依組長要求拉最新 main 重跑，commit `38a8df275c1d834a4b1d884ed2196f1ff5d5d91d`（2026-12-06 15:27 +08:00，決策 58） |
| #58（D 盲評與誤報補充）、#60（B 交接包 v1.2） | 12/06 的 main（38a8df2）已含兩者內容：`scores-D.txt`（md5 21c02a9c…）、`scores-D-fp.txt`（md5 dad2c6b8…）與我交的一致；`handoff/` 的 v1.2 檔案也在 main。#60 在 12/03 22:35 已合併，a5aa733 也已含這些檔，所以兩個 commit 的結果都是含這兩份內容的 main |
| 執行環境 | 雲端 Linux、Python 3.13.18、pytest 9.1.1，`pip install -r requirements-agent.txt` |
| 網路／金鑰／模型 | 沒用到：全部離線，0 次 LLM 呼叫，沒有連正式 Supabase |
| 凍結 | cases-v1，cases_digest `98af84030d45` |
| Prompt 版本（來源：`handoff/agent-version-changes.md`、`evaluation/v12-forward-manifest.csv`） | 前瞻第 1、2 批 researcher-v1.2.2／reviewer-v1.2.1（Agent v1）；前瞻第 3 批 researcher-v1.2.5／reviewer-v1.2.2（Agent v2）。這次沒有重跑任何模型，只是引用 |

## 二、離線驗證（實際命令與結果）

| # | 命令 | 結果 |
|---|---|---|
| 1 | `python3 -m pytest -q` | a5aa733：**572 passed**（54.46 秒）；38a8df2：**575 passed**（46.50 秒），exit 0 |
| 2 | `python3 scripts/build_freeze.py --verify --strict` | a5aa733 與 38a8df2 都一致（cases-v1，cases_digest 98af84030d45），exit 0 |
| 3 | `python3 scripts/check_cases.py` | 開發集 10 案、保留集 20 案、關係 2 條；錯誤 0，exit 0 |
| 4 | `python3 scripts/check_sources.py` | 檢查 35 列；錯誤 0，exit 0 |
| 5 | `python3 scripts/verify_fact_sheet.py` | 全部數字與 fact sheet 一致（2330：PE 28.74、PB 10.0；DCF 每股 975.52，WACC 9%、g 3%），exit 0 |
| 6 | `python3 scripts/build_forward_manifest.py --root . --json-out tmp/fm.json --csv-out tmp/fm.csv` | 9 列（已研究 9、通過覆核 4、證據不足 5、已發布 3）；重算出的 CSV 與 repo 內 `evaluation/v12-forward-manifest.csv` **逐位元相同**，exit 0 |
| 7 | 依 `handoff/data-reproduction.md` 的雜湊規則（文字檔 CRLF→LF 後 sha256；PDF、PNG、forward JSON 用原始位元組），逐筆核對 `handoff/data-manifest.json` 的 90 筆檔案（38a8df2） | 90／90 一致，0 不符、0 缺檔；27 個 FinMind 原始檔不進 git，這次沒核（5 個股價檔由組長端核對 5／5，決策 55） |

備註：`build_forward_manifest.py` 沒有 `--check` 參數（我第一次加了，exit 2），所以改用輸出再比對的方式。輸出檔跑完已刪除，沒有留在 repo。

## 三、邊界與攻擊案例回歸（第 2 項）

分組重跑，全部通過（對應 E 項目依 `evaluation/fault-and-security-w08.md`、`ui/v12-final-checks.md`）：

| 項目 | 測試檔 | 結果 |
|---|---|---|
| E04 安全阻擋（未知工具、假引用、他案／保留案 evidence id、來源文字當指令、未授權發布） | test_w08_safety、test_publication、test_jobs_queue | 68 passed |
| E02 預算上限（8 次含失敗、工具 10 次、補查輪數、429 重試） | test_budget_tools、test_provider_mock | 45 passed |
| E08 純讀與故障（讀頁面不啟動分析、版本庫連不上） | test_research_ui、test_audit_fixes、test_w12_store_down、test_home_redirect | 61 passed |
| E03 重複送件 20 次 | test_w08d_repeat20 | 2 passed |
| N04 前瞻不混入 cutoff 之後資料、保留集防護 | test_forward_guard、test_forward_eval、test_snapshot_holdout_guard、test_forward_inputs、test_forward_manifest | 68 passed |
| 正式實驗工具（匯出、分類、評分轉 CSV） | test_formal_runs、test_formal_reruns、test_classify_runs、test_export_for_scoring、test_scores_to_csv | 43 passed |

**未執行**：
- 瀏覽器邊界檢查 `scripts/w11_edge_check.py`：需要啟動網站與 Chromium，這個環境沒有裝瀏覽器，沒跑。A 的 W11 紀錄在 `ui/v12-edge-check.json`（我沒有重核）。
- E07 負載測試、E01 真實模型執行：需要線上服務與模型配額，沒做。

## 四、N01–N08 核對

依 `handoff/v12-capability-matrix.md` 第三節。「本次重跑」欄是我今天實際跑的；其餘沿用別人的簽核，**不是我重驗**。

| ID | 現況（矩陣） | 本次重跑 | 我的判斷 |
|---|---|---|---|
| N01 季度／YTD／TTM 與年度相容 | 已簽核 11/06 | test_review_time_ttm 等 31 passed；verify_fact_sheet 一致 | 沒有退步 |
| N02 同業／產業參照 | 已簽核 11/06；A 12/02 Render 回歸 ✅ | 前端測試通過（見 N03 列）；Render 畫面我沒有親自重看 | 沿用 A 的證據 |
| N03 收藏與已發布清單 | 已簽核 11/06 | test_w09_ui、test_w11_ui、test_research_ui 45 passed | 沒有退步（Render 清單 12/02 曾因版本庫連不上只剩 FIXTURE，14:16 恢復，A 已記錄） |
| N04 歷史可得時間、調整價、NA 分母 | 有測試，未簽核（W12-L） | 前瞻防護 68 passed | 測試面通過；簽核等 W12-L |
| N05 線上 PDF 持久、手機、未核准拒絕 | 證據齊，未簽核（W12-L） | test_online_pdf、test_w10_consistency 22 passed | 測試面通過；實機 8 項為 A 12/02 結果，**系統版本未記錄**，已請 A 補 |
| N06 關係圖 | 不驗收（F06 延後） | — | 不驗收，不列通過 |
| N07 選工具、補查 | 已簽核 11/06（附限制） | 預算與 mock 往返 45 passed | 沒有退步 |
| N08 2GB 實測、重整不啟動 job | 2GB 未開通、未實測；重整／連點 0 次模型請求已實測 | 純讀測試 61 passed | **2GB 未實測，不能寫通過**；簽核等 W12-L |

## 五、F04–F08 圖表定稿狀態

來源：`final-figure-register.md`（E 的八張圖登錄表）。

| 圖 | 內容 | 狀態 |
|---|---|---|
| F04 dual v2 停止原因與資源次數 | 開發集 10 筆，B 已核對與 D 紀錄一致 | 開發資料，可用；我這次**沒有重算** |
| F05 正式三模式品質比較 | 60 run | 對照表已公開；裁決已完成（決策 60）；各模式數字見 `evaluation/v12-formal-metrics.md`（初稿，待 B 核對、組長對數） |
| F06 正式三模式資源成本 | 每 job 上限口徑 | 只能放口徑；正式耗用待結果 |
| F07 NA 與不足證據處理 | 規則圖 | 規則可用；正式 NA 分布待結果 |
| F08 版本與前瞻成果分流 | Agent v1／v2 不混比 | 規則與 `handoff/agent-version-changes.md` 一致，可用 |

## 六、1／5／20 日前瞻報酬（12/06 完成）

依決策 58，股價與交易日曆由組長端用 FinMind 抓（未還原價，與前瞻快照同口徑）：`evaluation/forward/prices-20261204.csv`（78 列）、`trading-calendar-20261204.csv`（26 個交易日，10/30–12/04）。

命令（結果 exit 0，重跑一次輸出逐位元相同）：

`python3 scripts/forward_eval.py --signals evaluation/forward/signals-9.json --prices evaluation/forward/prices-20261204.csv --calendar evaluation/forward/trading-calendar-20261204.csv --actions evaluation/forward/actions.json --as-of 2026-12-06T15:30:00+08:00 --out evaluation/v12-forward-returns-20261204.csv --summary-out evaluation/v12-forward-returns-20261204-summary.json`

- `evaluation/forward/signals-9.json`：由 `evaluation/v12-forward-manifest.csv` 9 列整理（signal_id、ticker、cutoff、direction）；9 份方向都是 none，所以只列報酬，不算命中率（命中分母 0）。
- `evaluation/forward/actions.json`：取自 `research/forward-batch-1-sources.json` 的 corporate_actions（2330 除息日 2026-12-10；2454 除息日 2027-01-05）。第 3 批觀察窗內有台積電 12/10 除息，只標記、報酬不調整。
- 規則：進場＝cutoff 後下一交易日開盤；D1／D5／D20＝第 1／5／20 個持有交易日收盤；raw 未還原。
- 版本：第 1、2 批是 Agent v1，第 3 批是 Agent v2（版本規則要求前瞻報告逐份標版本，見 `handoff/agent-version-changes.md`），不混著比。
- 結果（小樣本觀察，不證明預測能力）：

| 訊號 | Agent 版本 | 進場日（開盤） | D1 | D5 | D20 |
|---|---|---|---|---|---|
| fwd1-2330 | v1 | 2026-11-02 | +0.87% | -7.58% | -5.63% |
| fwd1-2317 | v1 | 2026-11-02 | +2.66% | -8.18% | -10.43% |
| fwd1-2454 | v1 | 2026-11-02 | +4.75% | -10.55% | -2.90% |
| fwd2-2330 | v1 | 2026-11-09 | +1.13% | +6.33% | +2.26% |
| fwd2-2317 | v1 | 2026-11-09 | +5.52% | +6.40% | -1.55% |
| fwd2-2454 | v1 | 2026-11-09 | +5.37% | +16.55% | +8.91% |
| fwd3-2330 | v2 | 2026-11-16 | -5.34% | -14.53% | NA（窗口超出日曆，12/11 收盤才可得） |
| fwd3-2317 | v2 | 2026-11-16 | -8.19% | -11.76% | NA（窗口超出日曆，12/11 收盤才可得） |
| fwd3-2454 | v2 | 2026-11-16 | -7.44% | -18.29% | NA（窗口超出日曆，12/11 收盤才可得） |

- 第 3 批 D20 是 12/11 收盤（17:30 後才可得），定稿時照規定記 NA；9 份中有 3 個 NA，原因都是 `window_beyond_calendar`。
- 5 份「證據不足」的訊號也列了報酬，因為它們是前瞻觀察的一部分；它們沒有方向，不影響任何命中率。
- 輸入檔 sha256（組長端記錄）：prices `0cdc2540620c…`、calendar `abb8291a6752…`。我這邊沒有重抓價格，只用這兩個檔。

## 七、第 1 項：用原始紀錄重算 metrics

**已執行（12/07，台北）。** 6 處評分差異已裁決（決策 60），`adjudication-final.csv` 已在 main。

做法：
- 各模式指標由 `scripts/formal_metrics.py` 從 `adjudication-final.csv`、`key.json`、`runs-v2.jsonl`、`classification-v2.csv` 算出，結果在 `evaluation/formal/metrics-v2.json` 與 `evaluation/v12-formal-metrics.md`；`--check` 可重算比對。
- 另用獨立的短程式只讀 `runs-v2.jsonl` 重算：67 列、每模式 20 個 run（重跑 4／0／3 次，共 7 次）；成功／證據不足為 workflow 12／8、single 12／8、dual 9／11；token 與主動秒數的中位數、p95 兩種算法一致。沒有丟失失敗的 run（分析用每個 run 最新一次；7 個伺服器錯誤已於 11/26 重跑，見 `evaluation/formal-v2-provider-errors.md`）。
- 合計核對：事實主張 89／89 有支持、誤報 10 份沒有且 2 份 NA，與決策 60 一致。

規則（決策 52、54、57）：引用數照 D 的數法；植入錯誤預期數每個陷阱記 1；缺少資料類被指出／修正只用 B 的判斷；CASE-24 三份整體結果記「不符合預期」。

尚未完成：
- 合理拒答率、資料完整卻拒答：要用保留案例「是否允許停在證據不足」的名單，該旗標只在封存檔，我沒有打開，等組長端補（`--allow-flags`）。
- 與組長用同一批檔案的重算結果對數：待組長（12/11 定稿前）。
- 作業完成率主要定義（成功或格式有效）待 B、組長確認。

## 八、限制與未解決

- 本次沒有重跑任何模型；沒有 live 呼叫。
- 回歸通過只代表程式與測試沒退步，不代表報告內容正確（「通過覆核」不等於內容正確）。
- 簽核欄：D 初稿，B 交叉評分＿＿＿＿，組長核准＿＿＿＿。
