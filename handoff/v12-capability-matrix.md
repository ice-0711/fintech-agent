# V1.2 功能能力清單（F01–F06）（W11-L）

- 2026-11-29 組長端整理｜待 A、D 技術交叉檢查，組長定案。
- 2026-12-02 組長端更新：2454 已發布、手機實機測試、報告版本庫停擺時的提示（決策第 53 節）。
- 2026-12-07 組長端更新（W12-L）：F04 裁決完成、前瞻報酬已算；F05 五個版本比對完成。全驗收見 `release/acceptance-checklist.md`。
- 依據：手冊第 04 章「六項網站功能規格與驗收」。每一項只依 main 上查得到的證據判定（簽核紀錄、測試、驗收文件）；找不到證據的寫「未核對」，沒做的寫「未做」，不寫完成百分比。
- 狀態用語：**已簽核**＝組長已在閘門或決策文件簽核；**部分達成**＝有完成條件沒做到；**進行中**＝還在執行；**延後**＝依決定轉後續版本，沒有上線。
- 本檔不含任何保留集案例的內容，也不放實驗結果數字（正式實驗的結果待盲評與 D 的結果）。

## 一、總表

| ID | 功能 | 狀態 | 一句話 |
|---|---|---|---|
| F01 | 季度資料：原始季資料、可得時間、季度／TTM／年度分層 | 已簽核（N01，11/06） | 財報分四種口徑，TTM 只用四個連續季度；新季別全部納入或全部不納入 |
| F02 | 2454 同業比較：2379、3034，2330 為產業參照 | 已簽核（N02，11/06） | 由程式計算、不叫模型；2330 不進同業平均 |
| F03 | 收藏儀表板 | 已簽核（N03，11/06） | 收藏只存在這台瀏覽器（最多 5 檔）；清單只讀已發布報告 |
| F04 | 研究驗證：evidence-replay、9 份前瞻、回歸測試 | 進行中 | 保留集 60 run 與重跑都跑完，盲評與裁決完成（決策 60），各模式指標待 D；前瞻 1、5 日與第 1、2 批 20 日報酬已算（決策 59） |
| F05 | 網站與同版本 PDF | 達成（三檔都已發布） | 2317、2330（Agent v1）與 2454（Agent v2，12/02）都可預覽下載；5 個已發布版本的網頁與 PDF 比對 0 缺（A，12/06） |
| F06 | 小型 2D 產業關聯圖（條件式） | **延後，沒有上線** | 網站與 PDF 都沒有 2D 圖；只有已核實的資料表與設計稿 |

## 二、各功能的實作、未做、限制與證據

### F01 季度資料

| 項目 | 狀況 | 證據 |
|---|---|---|
| 口徑分層：single_quarter／ytd／annual／instant | 已做 | `data-contract.md`（B，第一段凍結）；`docs/v12-quarterly-peer-method.md` 第一節（組長 11/08 核准） |
| 累計轉單季只在同公司、同年度、同口徑、前期齊全時做 | 已做 | `docs/v12-quarterly-peer-method.md` 第二節 |
| TTM 只用四個連續單季；不齊就回 null 並附原因 | 已做 | 同上第三節；`tests/test_review_time_ttm.py`（16 項） |
| 財報期和可得時間分開；不知道公告時間就用 captured_at，不倒填 | 已做 | `data-contract.md`；B 驗收表 W02 列（`docs/B-W01-W09-acceptance.md`） |
| 三檔有來源樣本與缺值處理 | 已做 | `data/financial-snapshots.json`、`data/v12-adapter-tests.md`（B，W03）；B 驗收表 W03 列；`tests/test_tool_fixtures.py`（41 項） |
| 季度／YTD／TTM 與年度相容回歸（N01） | 已簽核 11/06 | `handoff/W06-gate-v12.md` 第 2 節：TR-14 已修、當時全套測試通過、校準 v1 的 53 個事實數值經 B 的程式與來源核對一致 |
| 新一季財報 | 限制 | 新季別「全部納入或全部不納入」，前瞻三批都用到 2026Q2（`docs/v12-limitations-midterm.md` 1.3） |
| 舊網站的年度查詢頁 | 限制 | 舊查詢頁使用的 Supabase 專案約 11/06 起無法連線，組長 11/09 決定不修復、首頁改導向研究工作台（決策第 21 節） |

### F02 2454 同業比較

| 項目 | 狀況 | 證據 |
|---|---|---|
| `calculate_metrics(operation="peer_comparison")`，最多 4 家 | 已做 | `agents/calculator.py`、`agents/tools.py`；`tests/test_budget_tools.py`、`tests/test_adapter_tools.py` |
| 2330 標「產業參照」，不進同業統計 | 已做 | `data/v12-peer-snapshot.json`；`graph-approved.json` 的 peer_panel（2330 `include_in_peer_stats: false`）；B 驗收表 W04 列 |
| 同一報價基準日 | 已做 | `data/v12-peer-snapshot.json`（price_as_of 2026-09-30） |
| 財報期不同的同業都計入、逐列標季別，網站標「同業財報期不同」 | 已做（11/02 核定） | 決策第 11 節；`handoff/W06-gate-v12.md` 第 2 節 N02 |
| 網站比較面板；不觸發模型 | 已做 | `research_ui/comparison.py`；`performance/v12-read-only.json`（純讀時模型請求 0 次） |
| 2379、3034 與 2454 產品組合差異的說明 | 未核對 | 手冊要求 B 註明；本次沒有在 main 找到對應段落，待 B 指出位置 |
| 同業平均的買賣評級 | 不做 | 手冊第 04 章：第一版不計 |

### F03 收藏儀表板

| 項目 | 狀況 | 證據 |
|---|---|---|
| 收藏存在 localStorage，最多 5 檔，只存股票代號 | 已做 | `static/research.js`；`ui/v12-dashboard-acceptance.md`（A） |
| 已發布清單讀真實的 `report_versions` | 已做 | `handoff/W06-gate-v12.md` 第 2 節 N03；11/02 第一份 LIVE 報告公開 |
| 估值狀態：差距 ±15% 為本專題的顯示門檻，缺關鍵參數顯示「無法判定」 | 已做 | `research_ui/risk.py`；`tests/test_review_risk.py`（42 項） |
| 資料品質風險高／中／低，不代表股價風險 | 已做 | `research_ui/risk.py`；`docs/v12-quarterly-peer-method.md` 第七節 |
| 重整保留收藏；收藏、排序、開舊報告不啟動新研究 | 已做 | `ui/v12-dashboard-acceptance.md` 第 2 節；`performance/v12-click-check.json` |
| 跨裝置同步 | 不做 | 手冊範圍外；換裝置、換瀏覽器或清除資料後收藏就不在（`docs/v12-limitations-midterm.md` 1.4） |
| 手機實機 | 已測（12/02） | A 以 iPhone 16／Safari／4G 開 Render：清單、報告、來源抽屜、PDF 預覽與下載都正常（`ui/v12-final-checks.md` 第四節） |

### F04 研究驗證

| 項目 | 狀況 | 證據 |
|---|---|---|
| 30 案凍結（10 開發／20 保留） | 已做 | `data-freeze.md` 第七節（cases_digest 98af84030d45） |
| 開發集三模式校準（Agent v1） | 已簽核 11/06 | D 評分、B 交叉評分（`handoff/W06-gate-v12.md` 第 9 節） |
| 開發集 dual（Agent v2） | D 已評分 | `evaluation/d-drafts/calib-v2-scores-D.txt`；與 Agent v1 分開呈現 |
| 保留集正式實驗 60 run | 已跑完（11/16–11/25）；7 個伺服器錯誤的 run 11/26 重跑完成 | `evaluation/ops-batch-1.md`、`evaluation/ops-batch2.md`、`evaluation/formal-v2-provider-errors.md` |
| 盲評評分與裁決 | 進行中（11/28 匯出） | `evaluation/formal/scoring-v2/key-commitment.json`；決策第 49–51 節 |
| 前瞻 9 份（10/30、11/06、11/13 各三檔） | 都已產出並保留紀錄，停在證據不足的也保留 | `evaluation/v12-forward-manifest.csv`（B）；`research/forward-batch-1.json`、`-2.json`、`-3.json` |
| 1／5／20 交易日報酬 | 已算（D，12/06，決策 59）：9 份的 1、5 日與第 1、2 批的 20 日；第 3 批 20 日 12/11 收盤後才有，定稿記 NA | `scripts/forward_eval.py`（D）；`tests/test_forward_eval.py`（29 項） |
| 確定性回歸測試 | 572 項通過（12/02） | `tests/` |
| 不混入 cutoff 之後的資料 | 有防護 | `tests/test_forward_guard.py`（15 項）、`tests/test_snapshot_holdout_guard.py` |
| 限制 | — | evidence-replay 不是無偏回測；9 份前瞻是小樣本觀察；「通過覆核」不等於內容正確；盲評有 3 份看得出模式（決策第 51 節）（`docs/v12-evaluation-method.md`） |
| 版本 | — | 校準 v1、前瞻第 1、2 批是 Agent v1；正式實驗、前瞻第 3 批是 Agent v2，不放同一張表比較（`handoff/agent-version-changes.md`） |

### F05 網站與同版本 PDF

| 項目 | 狀況 | 證據 |
|---|---|---|
| 網站預覽與下載 PDF | 已做 | Render（`handoff/deployment-v1.md` 第四節）；`tests/test_online_pdf.py`（20 項） |
| 同一份核准 JSON 產網站與 PDF；人工核准後才公開；已發布版本不覆寫 | 已做 | `agents/publication.py`、`research_ui/report_pdf.py`、`research_ui/storage_supabase.py`、`supabase_migrations/20261028_report_versions_store.sql`；`tests/test_publication.py`（7 項）；`test_online_pdf.py` 的「核准前不公開」「未發布版本沒有 PDF」「新版本保留舊版」「Storage 只寫一次」 |
| 已發布報告 | 2317、2330（Agent v1；報告第 2 版 11/09 發布）；2454（Agent v2；報告第 1 版 12/02 發布） | `evaluation/v12-forward-manifest.csv`（B）；決策第 20、53 節 |
| 2454 已發布報告 | 已做（12/02） | 前瞻第 3 批，報告第 1 版 `rv-7a55db06…`；組長 15:14 在 Render 核准、15:15 發布（決策第 53 節）。引用時標 Agent v2；第 3 批晚於截止 16 分鐘產生、財報到 2026Q2、第三季財報 Agent 只看到摘要（B 稽核） |
| PDF 與版本紀錄一致 | 已核對 | 11/02 下載的 PDF hash 與版本紀錄一致（`handoff/deployment-v1.md` 第四節）；12/02 2317、2330 第 2 版（A，`design/final-web-pdf-acceptance.md` 第四節）與 2454 第 1 版（決策第 53 節）下載的 PDF sha256 都等於 pdf_hash |
| 重新部署後仍可讀；備份還原 | 已演練 | `handoff/backup-restore-log.md`（11/02、11/09、12/02） |
| 報告版本庫連不上 | 已處理顯示（12/02 部署） | 報告、PDF、來源抽屜回 503 並說明「報告沒有被撤下」（PR #59，`design/final-web-pdf-acceptance.md` 第三節）；12/02 13:33–14:16 測試專案曾連不上、自行恢復，原因待組長查 |
| 純讀 0 次模型呼叫 | 已做 | Render 不設 Gemini 金鑰（決策第 12 節）；`test_online_pdf.py` 的「公開讀取不呼叫模型」；`performance/v12-read-only.json` |
| 記憶體 | 限制 | Render Free 512 MB，看不到記憶體圖，峰值無法量測；本機量測每份 PDF 峰值約 468–479 MB（A，`design/performance-w08.md`） |
| 容量 80% 停止線 | 未實作 | 組長 11/02 原則採用（決策第 11 節；`docs/v12-limitations-midterm.md` 1.3） |
| 手機預覽 | 已實機測試（12/02） | 同 F03 |
| 研究入口 | 不開放 | 展示用標明 REPLAY 的真實執行紀錄（決策第 34 節） |

### F06 小型 2D 產業關聯圖（條件式）

| 項目 | 狀況 | 證據 |
|---|---|---|
| 互動 2D 圖（最多 20 點、30 線，來源面板、搜尋、手機列表） | **未做，延後到後續版本** | 組長 10/22 決定延後（`handoff/W06-gate-v12.md` 第 4 節）；A 11/05 檢查、11/06 關閉本版範圍（`ui/v12-graph-check.md`） |
| 網站與 PDF | 沒有 2D 圖，不能說已上線 | `ui/v12-graph-check.md` |
| 已核實的資料表 | 有：核准關係 2 條、節點 3 個（graph-v1，10/25） | `graph-approved.json`；`graph-reviewed.csv`、`graph-source-register.csv`（凍結檔） |
| 設計稿 | 有 | `ui/v12-graph-draft/`（README 寫明延後） |
| 驗收 N06 | 不驗收 | 決策第五節 |
| D 的來源與節點上限抽核 | 未執行（沒有圖） | `evaluation/v12-load-graph-check.md` |

## 三、驗收項 N01–N08 對照

| ID | 內容（手冊第 04 章） | 狀況 | 證據 |
|---|---|---|---|
| N01 | 季度／YTD／TTM 及年度相容回歸 | 已簽核 11/06 | `handoff/W06-gate-v12.md` 第 2 節 |
| N02 | 同業／參照角色、五指標、NA、可得時間 | 已簽核 11/06 | 同上 |
| N03 | 收藏及已發布清單、狀態與時間 | 已簽核 11/06 | 同上 |
| N04 | 歷史可得時間、調整價格、NA 分母 | 有測試，未簽核 | `tests/test_forward_guard.py`、`tests/test_forward_eval.py`；`get_price_window` 照原樣回傳 synthetic_adjusted（決策第 27 節） |
| N05 | 線上 PDF 持久、手機、未核准拒絕 | 證據齊、未簽核：持久與未核准拒絕有測試與演練；手機 12/02 實機 8 項通過 | `tests/test_online_pdf.py`；`handoff/backup-restore-log.md`；`ui/v12-final-checks.md` 第四節 |
| N06 | 圖的資料來源、上限、2D、0 次模型呼叫（條件式） | 不驗收（F06 延後） | 決策第五節 |
| N07 | Researcher 選工具、Reviewer 發現矛盾後補查 | 已簽核 11/06（附限制） | `handoff/W06-gate-v12.md` 第 2 節 |
| N08 | 2GB 實測；重整 4–5 檔不啟動昂貴 job | 2GB 沒有開通、未實測；重整與連點不啟動 job、模型請求 0 次已實測 | `operations/v12-resource-gate.md`；`design/performance-w08.md`；`performance/v12-click-check.json` |

N04、N05、N08 的正式簽核排在 W12-L 的全驗收。

## 四、還沒做的與提供人

| 項目 | 提供人 |
|---|---|
| ~~2454 的網頁與 PDF 一致性比對；第 3 份 PDF 放進 `deliverables/final-pdfs/`~~（12/06 完成，PR #64） | A |
| 前瞻 1／5／20 交易日報酬 | D |
| 盲評評分與裁決 | B、D 評分；組長裁決 |
| 2379、3034 產品組合差異說明的位置 | B |
| 容量 80% 停止線寫進發布流程 | 組長 |
| 報告版本庫 12/02 停擺的原因（Supabase 後台） | 組長 |
| Render 記憶體（是否升級） | 組長 |
| F06 | 後續版本 |
| N01–N08 逐項全驗收 | W12-L（組長；A、D 交叉檢查） |

## 資料來源

- 手冊：`docs/handbook_V1.2/04_六項網站功能規格.html`
- 組長：`handoff/W06-gate-v12.md`、`handoff/decisions-2026-10.md`、`handoff/deployment-v1.md`、`handoff/backup-restore-log.md`、`operations/v12-resource-gate.md`、`evaluation/ops-batch-1.md`、`evaluation/ops-batch2.md`、`evaluation/formal-v2-provider-errors.md`
- A：`ui/v12-dashboard-acceptance.md`、`ui/v12-graph-check.md`、`design/final-web-pdf-acceptance.md`、`ui/v12-final-checks.md`、`design/performance-w08.md`、`performance/v12-read-only.json`、`performance/v12-click-check.json`
- B：`data-contract.md`、`docs/B-W01-W09-acceptance.md`、`data/v12-peer-snapshot.json`、`evaluation/v12-forward-manifest.csv`
- C：`docs/v12-quarterly-peer-method.md`、`docs/v12-limitations-midterm.md`
- D：`evaluation/v12-load-graph-check.md`、`evaluation/d-drafts/calib-v2-scores-D.txt`、`scripts/forward_eval.py`
