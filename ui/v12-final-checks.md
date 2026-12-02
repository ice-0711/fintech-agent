# W12-A｜最終檢查：N02／N03／N05／N06、備援錄影、交 E 的圖

- 負責：A（陳柏臣）｜日期：2026-12-02（台北）｜驗收人：組長；N 項核對：D
- 分支：`codex/W11-W12-A`（基於 main f6ce6b5）
- 相關：`design/final-web-pdf-acceptance.md`（網站與 PDF 驗收、12/02 Render 故障）、`design/final-ui-check.md`

## 一、給 D 核對的 N 項

N02、N03 已於 11/06 簽核（`handoff/W06-gate-v12.md` 第 2 節）；這裡是 W12 的回歸結果，請 D 對照原本的 UI 需求確認有沒有退步。

| ID | 原本要求（D 的 v12 驗收矩陣） | W12 回歸 | 證據 | 請 D 確認 |
|---|---|---|---|---|
| N02 | 同業／產業參照角色、五項指標、NA、可得時間；2330 標產業參照、不進同業平均 | ✅ Render 12/02 13:37：2454 標的、2379／3034 同業、2330 產業參照，皆 2026Q2，NA 照常顯示 | Render 實測（`/api/ui/comparison/2454`）；`tests/test_research_ui.py`、`tests/test_review_risk.py` | 顯示與 11/06 簽核時一致 |
| N03 | 收藏與已發布清單、狀態與時間；收藏、排序、開舊報告不啟動分析 | ✅ 本機：0 次模型呼叫、0 個非 GET 請求；⚠️ Render 12/02 13:33 起清單只剩 FIXTURE（版本庫連不上，報告沒有被撤下） | `ui/v12-final-read-only-click-check.json`；`screenshots/w12/` | 故障期間的畫面是否接受「修後」版本（清單上方說明＋重新讀取） |
| N05 | 線上 PDF 持久、手機可讀、未核准版本被拒 | 持久：✅ 11/09 與 11/18 下載位元組相同；未核准拒絕：✅；手機：瀏覽器模擬 ✅、**實機未測**；⚠️ 今天 Render 上 PDF 打不開 | `design/final-web-pdf-acceptance.md` 第四、五節 | 實機測試等版本庫恢復後補；是否可先以模擬簽部分通過 |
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
| 已發布報告 | `S04-report-2330-v2-1440-from-1118.jpg` | 版本、資料截止、來源、PDF 在同一頁 | — |
| 來源可追溯 | `S04-drawer-2330-v2-375-from-1118.jpg` | 每個主張可點到保存的原文段落與 hash | — |
| 手機與 PDF | `S06-mobile-report-pdf-buttons-2330-v2-375-from-1118.jpg`、`S06-mobile-pdf-preview-2330-v2-375-from-1118.jpg` | 手機可讀、PDF 可直接開 | — |

- 390 寬的版本在同一資料夾，檔名結尾 `-390`。
- S04、S06 是 11/18 拍的；版本庫恢復、本分支部署後 A 會重拍並通知 E 替換（檔名不變，只去掉 `-from-1118`）。
- 還沒有的結果（正式實驗數字）不要從圖上推估，寫「待正式實驗」。
