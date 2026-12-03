# S01–S06 最終截圖（A，W11）

- 擷取：2026-12-02 13:36–14:25（台北，各張時間見下），Render https://fintech-agent-di0z.onrender.com/research
- 方式：Claude 桌面 App 內建瀏覽器實際開啟，html2canvas 1.4.1 擷取（scale 2），沒有修圖；390 寬為內建瀏覽器手機尺寸
- 擷取當下 Render 跑的是 main f6ce6b5 之前已部署的版本（本分支的修正還沒合併部署）
- S01、S02、S03、S05：13:36–13:38 擷取。當時報告版本庫（Supabase）連不上（見 `design/final-web-pdf-acceptance.md` 第三節），但回放不經過版本庫，畫面不受影響。
- S04、S06：版本庫 14:16 恢復後，14:22–14:25 重拍。「1440」「375」是內建瀏覽器模擬的視窗寬度；S06 PDF 預覽是瀏覽器窗格截圖（內建 PDF 檢視器，html2canvas 拍不到）。
- 報告頁上「1.」編號是 html2canvas 把 PDF 預覽折疊列畫成編號，實際頁面沒有；來源抽屜註腳是 Render 上目前的舊文字，本分支部署後會換成 W11 的新說明。

給 E 用的時候，依 AGENTS.md 第五節：REPLAY 圖旁放短標籤「重播畫面」；LIVE 圖不用加標籤；檔名、版本、網址放備註欄或附錄。

| 檔案 | 畫面 | 網址 | 版本 | 標籤 | 這張圖要看什麼 |
|---|---|---|---|---|---|
| `S01-research-entry-1440.jpg`／`-390.jpg` | S01 研究入口 | `/research` | — | LIVE 網站 | 三檔入口與回放入口；「送出研究」是停用狀態並寫明原因（正式授權由組長決定），公開頁不會啟動研究 |
| `S02-status-budget-replay-case04-1440.jpg`／`-390.jpg` | S02 狀態與預算 | `/research?replay=calib-v2-rules-check-1115-dual:CASE-04` | Agent v2（題目送 task） | REPLAY | 一個 job 的階段、停止原因、模型請求 x/8、工具 x/10、補查 x/2、時間 x/180s 都看得到；寫明是重播、不發布 |
| `S02b-trace-replay-case04-1440.jpg` | S02 工具軌跡 | 同上 | 同上 | REPLAY | 每一步呼叫了哪個工具、拿到哪個觀察編號 |
| `S03-review-revise-pass-replay-case19-1440.jpg`／`-390.jpg` | S03 覆核與修正 | `/research?replay=calib-v2-task-rehearsal-1114-dual:CASE-19` | Agent v2（題目送 task） | REPLAY | 第 1 輪覆核退件（要求補查）→ 第 2 輪通過；退件項目與草稿版本都保留 |
| `S03-status-replay-case19-1440.jpg` | S03 狀態 | 同上 | 同上 | REPLAY | 補查 1/2 輪、模型請求 8/8、停止原因 review_pass；紀錄日期是 11/14 覆核規則修正前（第 1 輪退件來自程式規則，模型當輪判通過，見 `design/replay-demo-paths-1115.md`） |
| `S04-report-2330-v2-1440.jpg` | S04 已發布報告 | `/research?report=rv-db6b0e1b-…` | 2330 報告第 2 版（Agent v1 產出） | LIVE | 版本、資料截止、快照、PDF 按鈕、季度表、DCF 在同一頁 |
| `S04-drawer-2330-v2-375.jpg` | S04 來源抽屜（手機） | 同上 | 同上 | LIVE | 來源 hash 吻合、cutoff 前可得、保存的段落 |
| `S05-insufficient-status-replay-case15-1440.jpg`／`-390.jpg` | S05 資料不足 | `/research?replay=calib-v2-rules-check-1115-dual:CASE-15` | Agent v2（題目送 task） | REPLAY | 停止原因是資料不足，畫面照實顯示，沒有被藏起來或改寫成通過 |
| `S05-insufficient-draft-replay-case15-1440.jpg` | S05 草稿 | 同上 | 同上 | REPLAY | 草稿標 insufficient、列出未知事項；「核准發布」按鈕不能按 |
| `S06-mobile-report-pdf-buttons-2330-v2-375.jpg` | S06 手機報告 | 同 S04 | 同 S04 | LIVE | 手機寬度沒有溢出；「預覽 PDF／下載 PDF」按鈕高 40 px、沒被遮住 |
| `S06-mobile-pdf-preview-2330-v2-375.jpg` | S06 手機 PDF | `/api/ui/reports/rv-db6b0e1b-….pdf` | 同 S04 | LIVE | 手機尺寸按「預覽 PDF」直接開啟 3 頁 PDF（內建瀏覽器的檢視器；實機畫面依手機系統而定） |

## 可播放的軌跡

| 用途 | 位置 | 內容 |
|---|---|---|
| 網站上直接播放 | 上表 S02／S03／S05 的三個 `?replay=` 網址 | 回放頁不呼叫模型，只讀紀錄檔；Render 版本庫故障不影響回放（回放讀的是 repo 內的紀錄檔） |
| 錄影（Agent v2 回放三條路徑） | `demo/sample-replays-v2-task.mp4` | 11/15 錄製；正常通過、覆核後修正通過、資料不足 |
| 錄影（Render LIVE 報告 → 來源 → PDF） | `demo/sample-w09-render-live.mp4` | 11/14 錄製；Agent v1 報告第 2 版 |

不同 Agent 版本的畫面不要排在同一張比較表裡（AGENTS.md 第二節第 2 點）。
