# W12-A｜最終檢查：N02／N03／N05／N06、備援錄影、交 E 的圖

- 負責：A（陳柏臣）｜日期：2026-12-02（台北）｜驗收人：組長；N 項核對：D
- 分支：`codex/W11-W12-A`（基於 main f6ce6b5）
- 相關：`design/final-web-pdf-acceptance.md`（網站與 PDF 驗收、12/02 Render 故障）、`design/final-ui-check.md`

## 一、給 D 核對的 N 項

N02、N03 已於 11/06 簽核（`handoff/W06-gate-v12.md` 第 2 節）；這裡是 W12 的回歸結果，請 D 對照原本的 UI 需求確認有沒有退步。

| ID | 原本要求（D 的 v12 驗收矩陣） | W12 回歸 | 證據 | 請 D 確認 |
|---|---|---|---|---|
| N02 | 同業／產業參照角色、五項指標、NA、可得時間；2330 標產業參照、不進同業平均 | ✅ Render 12/02 13:37：2454 標的、2379／3034 同業、2330 產業參照，皆 2026Q2，NA 照常顯示 | Render 實測（`/api/ui/comparison/2454`）；`tests/test_research_ui.py`、`tests/test_review_risk.py` | 顯示與 11/06 簽核時一致 |
| N03 | 收藏與已發布清單、狀態與時間；收藏、排序、開舊報告不啟動分析 | ✅ 本機：0 次模型呼叫、0 個非 GET 請求；Render 12/02 13:33–14:16 版本庫連不上時清單只剩 FIXTURE，14:16 恢復後清單回到 2 份 LIVE | `ui/v12-final-read-only-click-check.json`；`screenshots/w12/` | 故障期間的畫面是否接受「修後」版本（清單上方說明＋重新讀取） |
| N05 | 線上 PDF 持久、手機可讀、未核准版本被拒 | 持久：✅ 11/09、11/18、12/02 三次讀到的 PDF sha256 相同；未核准拒絕：✅；手機：瀏覽器模擬 ✅；**實機 iPhone 16／Safari／4G ✅**（12/02 14:38–14:41，第四節；下載存檔只截到 Safari 開啟畫面） | `design/final-web-pdf-acceptance.md` 第四、五節 | 實機結果是否足以簽 N05；下載存檔是否要再補一張「儲存到檔案」截圖 |
| N06 | 圖的來源、節點與關係上限、2D、0 次 LLM（條件式） | **不驗收**：F06 延後（組長 10/22）。網站沒有關係圖頁，文件與截圖沒有說關係圖已上線 | `handoff/decisions-2026-10.md` 第五節；`ui/v12-graph-check.md` | 與核心失敗分開記錄 |

## 二、備援錄影素材與操作說明

現場網站打不開（冷啟動、版本庫故障、網路）時用這些。

### 備援素材

| 檔案 | 內容 | 版本 | 標籤 |
|---|---|---|---|
| `demo/sample-replays-v2-task.mp4` | 三條示範路徑：正常通過、覆核後修正通過、資料不足 | Agent v2（題目送 task） | 重播畫面 |
| `demo/sample-w09-render-live.mp4` | Render 已發布報告 → 來源抽屜 → PDF 預覽／下載 | 報告第 2 版（Agent v1 產出） | 不需標籤（LIVE） |
| `deliverables/final-pdfs/` 兩份 PDF | 可直接開啟的 PDF 原檔 | 報告第 2 版（Agent v1 產出） | — |
| `screenshots/S01-S06-final/` | S01–S06 截圖（說明見同資料夾 README） | 見 README | 回放圖標「重播畫面」 |

兩段錄影是不同 Agent 版本，播放時分開講，不放在同一頁比較。

### 現場操作步驟

1. **提前 2 分鐘喚醒**：開 https://fintech-agent-di0z.onrender.com/research，看到「伺服器回應較慢…」就等，約 50 秒會好。
2. **路徑 ① 正常通過**：研究入口下方「選擇一次真實執行紀錄」→ 選開頭標「★示範：正常通過」的 CASE-04 → 開啟回放。或直接開 `/research?replay=calib-v2-rules-check-1115-dual:CASE-04`。要講：狀態、預算條、工具軌跡、覆核通過但不發布。
3. **路徑 ② 覆核後修正**：選「★示範：覆核要求補查後修正通過」（CASE-19）。要講：第 1 輪退件、補查 1/2、第 2 輪通過。注意：這筆紀錄是 11/14 覆核規則修正前，第 1 輪退件來自程式規則（`design/replay-demo-paths-1115.md`）。
4. **路徑 ③ 資料不足**：選「★示範：資料不足停止」（CASE-15）。要講：停止原因、insufficient 草稿、核准按鈕不能按。
5. **已發布報告 → 來源 → PDF**：在「收藏與已發布研究」按 2330 或 2317 的「開啟報告」→ 點主張後面的來源 ID 開抽屜 → 按「預覽 PDF」。
6. **出狀況時**：
   - 等超過 90 秒還沒好 → 改播錄影。
   - 清單只剩 FIXTURE、或報告頁說「報告版本庫暫時連不上」→ 步驟 5 改播 `demo/sample-w09-render-live.mp4`，或直接開 `deliverables/final-pdfs/` 的 PDF；步驟 2–4 的回放不受影響，照常操作。
   - 不要在現場按「送出研究」；公開頁本來就停用。

## 三、交給 E 的最終圖片

依 AGENTS.md 第五節：正文頁每張圖寫「這張圖要看什麼」；回放圖旁放短標籤「重播畫面」；檔名、版本、網址放備註欄或附錄「資料來源與版本」。

| 用途建議 | 檔案 | 這張圖要看什麼 | 標籤 |
|---|---|---|---|
| 系統入口 | `screenshots/S01-S06-final/S01-research-entry-1440.jpg` | 公開頁只讀，研究入口停用並說明原因 | — |
| 研究過程透明 | `S02-status-budget-replay-case04-1440.jpg` | 每個 job 的預算上限與用量都看得到 | 重播畫面 |
| 工具軌跡 | `S02b-trace-replay-case04-1440.jpg` | 模型自己選工具，每一步都留紀錄 | 重播畫面 |
| 覆核機制 | `S03-review-revise-pass-replay-case19-1440.jpg` | 覆核退件 → 補查 → 通過，舊草稿保留 | 重播畫面 |
| 資料不足不硬寫 | `S05-insufficient-draft-replay-case15-1440.jpg` | 資料不足就停，不能核准發布 | 重播畫面 |
| 已發布報告 | `S04-report-2330-v2-1440.jpg` | 版本、資料截止、來源、PDF 在同一頁 | — |
| 來源可追溯 | `S04-drawer-2330-v2-375.jpg` | 每個主張可點到保存的原文段落與 hash | — |
| 手機與 PDF | `S06-mobile-report-pdf-buttons-2330-v2-375.jpg`、`S06-mobile-pdf-preview-2330-v2-375.jpg` | 手機可讀、PDF 可直接開 | — |

- 390 寬的版本在同一資料夾，檔名結尾 `-390`。
- S04、S06 已於 12/02 14:22–14:25 在 Render 重拍（版本庫恢復後）。
- 還沒有的結果（正式實驗數字）不要從圖上推估，寫「待正式實驗」。

## 四、手機實機測試（A，2026-12-02 14:38–14:41 完成）

N05「手機可讀」原本只有瀏覽器模擬，這一節是實機補測。只讀操作，不會啟動研究、不會改資料。

**事前**：先用電腦開一次 https://fintech-agent-di0z.onrender.com/research 喚醒伺服器（約 50 秒），再用手機測。手機用行動網路或非家裡的 Wi-Fi 都可以，這樣也同時證明「非本機可下載」。

| # | 步驟 | 通過條件 | 結果（✅／❌＋備註） |
|---|---|---|---|
| 1 | 手機瀏覽器開 `/research` | 頁面完整，左右不能滑動（沒有水平溢出） || ✅ 各頁都在螢幕寬度內，長公司名稱與版本 ID 換行顯示（見下列各張；沒有另拍頁首） |
| 2 | 「收藏與已發布研究」看清單 | 有 2317、2330 兩份 LIVE，另有 3 份標「FIXTURE」的測試資料 || ✅ 2317、2330 標 LIVE＋已發布，卡片上有「預覽 PDF／下載 PDF」；2454、2330、2317 三份標 FIXTURE、寫「線上 PDF 尚未提供」（`screenshots/w12/phone/phone-2-list-live-…`、`phone-2-list-fixture-…`） |
| 3 | 按 2330 的「開啟報告」 | 報告區顯示版本、資料截止、季度表、DCF；文字不被切掉 || ✅ 第 2 版（最新）、資料截止 2026/11/06 21:00、估值「市價高於模型估值」、DCF 每股 751.06 元；版本 ID 換行沒被切掉（`screenshots/w12/phone/phone-3-report-2330-…`） |
| 4 | 點主張後面的來源 ID（例如 `ev-fwd1-2330-rev-202609`） | 抽屜打開，看得到「hash 吻合」「cutoff 前可得」和原文段落；「關閉」按得到 || ✅ 「hash 吻合」「cutoff 前可得」、來源版本 `ev-fwd1-2330-rev-202609`、原文段落、記錄 hash＝重算 hash；「關閉」在畫面內（`screenshots/w12/phone/phone-4-drawer-2330-…`） |
| 5 | 按「預覽 PDF」 | 手機直接開啟 PDF，共 3 頁，中文正常 || ✅ Safari 直接開啟 PDF，第 1 頁中文正常，版本 ID 與報告 hash 和網頁相同（`screenshots/w12/phone/phone-5-pdf-preview-2330-…`） |
| 6 | 回上一頁，按「下載 PDF」 | 手機存下 `2330-v2-rv-db6b0e1b-….pdf`，能用手機開啟 || ⚠️ 按下後 Safari 同樣直接顯示 PDF（`screenshots/w12/phone/phone-6-pdf-download-2330-…`）。iPhone Safari 對 PDF 預設是開啟檢視，沒有截到「已存到檔案」的畫面；伺服器端下載回應為 attachment，已在電腦端驗證（`design/final-web-pdf-acceptance.md`）。可再用 Safari 分享 →「儲存到檔案」補一張 |
| 7 | 同樣開 2317 報告與 PDF | 同上；估值寫「無法判定」並附原因 || ✅ 2317 第 2 版：估值「無法判定：TTM FCF ≤ 0，5 年持平情境不適用」並附收盤價；PDF 顯示「1 of 3」，中文正常（`screenshots/w12/phone/phone-7-report-2317-…`、`phone-7-pdf-2317-…`） |
| 8 | 研究入口選一個 ★示範回放並開啟 | 顯示 REPLAY、Agent v2、預算條；不能送出研究 || ✅ ★示範：正常通過（CASE-04）：REPLAY、Agent v2、覆核通過（回放紀錄，不發布）、模型請求 6/8；入口上方寫「研究入口未啟用」（`screenshots/w12/phone/phone-8-replay-case04-…`） |
| 9 | 每個步驟截一張圖 | 截圖存到 `screenshots/w12/phone/`（檔名 `phone-<步驟>-<手機型號>.png`） || ✅ 9 張存於 `screenshots/w12/phone/`（檔名結尾 `-iphone16.png`） |

記錄：手機型號 iPhone 16、系統版本（未記錄）、瀏覽器 Safari、日期時間 2026-12-02 14:38–14:41（截圖狀態列時間）、網路 4G 行動網路（不是本機、也不是同一個網路）。

結論：8 項中 7 項通過、1 項（下載存檔）部分通過；手機可讀、從非本機開啟報告與 PDF 都有實機證據。測的是 Render 目前上線版本（本分支部署前），所以來源抽屜註腳仍是舊文字。

如果第 1–7 步有任何一步失敗，先截圖、記下時間，不要重試超過 2 次；網站顯示「報告版本庫暫時連不上」時，代表又是 Supabase 的問題，通知組長。
