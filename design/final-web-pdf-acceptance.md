# W12-A｜網站與 PDF 最終驗收

- 負責：A（陳柏臣）｜檢查日期：2026-12-02（台北）｜驗收人：組長｜期限：12/04（五）18:00
- 分支：`codex/W11-W12-A`（基於 main f6ce6b5）；程式 commit 57cad2c、097f42c（版本庫故障時的錯誤狀態）
- Render：https://fintech-agent-di0z.onrender.com/research（內建瀏覽器實測；容器連不到 onrender.com）
- 本機：與 Render 相同的 gunicorn 1 worker，另外計數模型呼叫與對外連線（`scripts/w08_counted_wsgi.py`）
- 相關：`design/final-ui-check.md`（W11 介面測試）、`ui/v12-final-checks.md`（N02／N03／N05／N06 與備援素材）

## 一、結論

| 驗收項目 | 結果 | 說明 |
|---|---|---|
| 非本機可下載網站 | ✅ | 12/02 14:38–14:48 用 iPhone 16（Safari、4G 行動網路）開 Render：清單、2330／2317 報告、來源抽屜、PDF 都正常，2330 PDF 存進「檔案」（376 KB）後可重新開啟（`screenshots/w12/phone/`）。14:17 電腦端實測：2317、2330 報告第 2 版的報告頁、PDF 預覽、PDF 下載（attachment）、來源抽屜都是 200。13:33–14:16 之間版本庫連不上（第三節），14:16 已恢復 |
| 390 與 1440 視覺通過 | ✅ | 本機 390／360／1440 共 15 次邊界檢查 0 溢出；S01–S06 全部是 12/02 在 Render 拍的；Render 375 寬報告頁沒有水平溢出、PDF 按鈕高 40 px |
| 未核准版本不公開 | ✅ | Render：不存在的版本拿不到內容；MOCK 送出 403、研究 API 401；本機測試涵蓋草稿不進清單 |
| PDF 重啟後可讀 | ✅ | 同一份 PDF 在 11/09、11/18、12/02 三次從 Render 讀取，sha256 都等於報告記錄的 pdf_hash；中間 Render 重新部署多次，12/02 14:04 也剛冷啟動過 |
| 圖未完成誠實說明 | ✅ | F06 2D 關係圖延後、N06 不驗收（組長 10/22）；網站與文件都沒有說關係圖已上線 |
| 錯誤狀態完整 | ✅（修後在本機） | 慢伺服器、503、找不到報告、找不到 job、版本庫連不上都有文字說明與重試；版本庫連不上的修正要合併部署後 Render 才會生效 |

## 二、三條示範路徑重跑（公開頁 0 次 LLM）

| 路徑 | 網址 | Agent 版本 | 結果 |
|---|---|---|---|
| ① 正常通過 | `/research?replay=calib-v2-rules-check-1115-dual:CASE-04` | v2（題目送 task） | ✅ Render 12/02 13:36 可開：review_pass，模型請求 6/8、工具 4/10、補查 0/2 |
| ② 覆核後修正通過 | `/research?replay=calib-v2-task-rehearsal-1114-dual:CASE-19` | v2（題目送 task） | ✅ Render 可開：第 1 輪退件、第 2 輪通過，補查 1/2 |
| ③ 資料不足停止 | `/research?replay=calib-v2-rules-check-1115-dual:CASE-15` | v2（題目送 task） | ✅ Render 可開：insufficient，核准按鈕停用 |

回放只讀 repo 內的紀錄檔，不經過報告版本庫，所以今天的故障不影響。

公開讀取 0 次 LLM（本機計數，`ui/v12-final-read-only-click-check.json`）：1440 與 390 各一輪，開頁、切換三檔 15 次、開報告 20 次、下載 PDF 2 次、開來源抽屜。伺服器計數變化：模型呼叫 0、模型 client 建立 0、Gemini adapter 0、完整財報抓取 0、對外連線 0；非 GET 請求 0；頁面錯誤 0。

## 三、12/02 Render 故障紀錄（13:33–14:16，已恢復）

| 時間（台北） | 觀察 |
|---|---|
| 13:33 前後 | 開已發布清單只剩 3 份 FIXTURE；開 LIVE 報告顯示「伺服器回應非 JSON（HTTP 500）」 |
| 13:37 | 錯誤內容：資料庫連線池回報找不到這個專案（tenant/user not found）。推測是報告測試專案 `fintech-agent-test` 被暫停或移除（**推測，未登入 Supabase 確認**） |
| 13:37 | `/api/ui/comparison/2454` 正常（2454 標的、2379／3034 同業、2330 產業參照，皆 2026Q2，NA 照常顯示）；回放正常 |
| 13:37 | 不存在的報告版本回 500、FIXTURE 的 PDF 回 500（平常是 404）——都是因為版本庫連不上 |
| 13:37 | MOCK 送出 403、`/api/research/jobs` POST 401（未啟用，正常） |
| 14:04（複查） | Render 剛冷啟動完（新的執行個體，不是舊連線卡住），已發布清單仍是同一個錯誤、0 份 LIVE；2330 報告與 PDF 仍 500；比較與回放正常 |
| 14:04（複查） | 從同一台電腦的瀏覽器連 supabase.com、api.supabase.com 都正常，但**這個專案自己的網址（資料庫 REST 與 Storage）完全連不上**。所以問題在專案本身（被暫停或移除），不是 Render 或網路；確切原因要登入 Supabase 後台才能確認 |
| 14:07（再複查） | 結果相同。錯誤裡的專案代號與 `publication/v12-state-tests.md` 記錄的 `REPORT_SUPABASE_URL` 相同，**Render 連的就是報告測試專案 `fintech-agent-test`**（10/28 決定的存放位置，沒有連錯）。測試專案的資料庫與 Storage 都連不上；舊網站用的正式專案網址連得到（該專案 11/06 起另有問題，只影響舊查詢頁，見決策紀錄） |
| **14:16 恢復** | 已發布清單回到 2 份 LIVE（2317、2330 報告第 2 版），`store_error` 為空；測試專案的資料庫與 Storage 網址都連得到。14:17 逐項核對：兩份報告 200、PDF 200 且 sha256 與 pdf_hash 相同（78194ccbac0e…、6376cd32d772…）、下載為 attachment、來源抽屜 200；不存在的版本與 FIXTURE PDF 回到 404。恢復原因未記錄（A 沒有後台權限） |

截圖：`screenshots/w12/w12-incident-render-list-1440.jpg`、`-390.jpg`、`w12-incident-render-report-1440.jpg`。

**問題在哪**：版本庫連不上時，網站把它當一般錯誤，清單看起來像報告被撤下，報告頁只說「非 JSON（HTTP 500）」，評審或組員會以為報告被刪了。

**A 這邊的修正**（只改顯示與錯誤回應，不改報告資料）：

- 版本庫連不上時，報告、PDF、來源抽屜回 503，訊息是「報告版本庫暫時連不上，已發布的報告與 PDF 暫時讀不到；報告沒有被撤下，請稍後再試。（這個錯誤不會讓網站改用其他資料，也不會啟動研究。）」
- 清單上方加紅框說明＋「重新讀取」按鈕，下面只剩 FIXTURE 時也講清楚。
- FIXTURE 的 PDF 不查版本庫，照常回 404。
- 測試：`tests/test_w12_store_down.py` 7 項；修後畫面 `screenshots/w12/w12-fix-local-store-down-list-390.png`、`w12-fix-local-store-down-report-1440.png`（本機模擬版本庫故障）。

**要組長處理**：到 Supabase 後台恢復 `fintech-agent-test`（或改連新的專案並更新 Render 的 `REPORT_*` 環境變數），並合併部署本分支。帳號與部署是組長的權限，A 沒有動。

## 四、三份 PDF

| 檔案 | 報告 | 頁數 | 大小 | sha256 前 12 碼 | 與報告記錄的 pdf_hash | 中文 |
|---|---|---|---|---|---|---|
| `deliverables/final-pdfs/2317-v2-rv-2ed6652e-….pdf` | 2317 報告第 2 版（Agent v1 產出，LIVE，資料截止 10/30 21:00） | 3 | 268,047 bytes | 78194ccbac0e | 相同 | 內嵌 Noto Sans CJK TC；1,134 個中文字，沒有亂碼字元；內文有版本 ID |
| `deliverables/final-pdfs/2330-v2-rv-db6b0e1b-….pdf` | 2330 報告第 2 版（Agent v1 產出，LIVE，資料截止 11/06 21:00） | 3 | 376,205 bytes | 6376cd32d772 | 相同 | 同上；1,158 個中文字 |
| 第 3 份（2454） | — | — | — | — | — | **待組長決定**：2454 尚未發布（決策 43），沒有核准版本就沒有 PDF；不用 FIXTURE 或草稿充數 |

- 來源：Render 下載原檔。11/09 17:44 與 11/18 10:28 兩次下載位元組完全相同；中間 main 有多次部署（例如 11/15、11/16 的 research_ui 更新），Render 每次部署都會重啟，PDF 仍從 Storage 讀回同一份。
- 兩份都是 Agent v1 的結果，不和 Agent v2 的回放放在同一張比較表。
- 「通過覆核」不等於「正確」：PDF 只代表這份報告通過覆核並經人工核准發布。

## 四之一、網頁與 PDF 一致性（Render 複驗）

版本庫恢復後，14:20–14:23 在 Render 重跑 W10 的三方比對（核准 JSON、網頁文字、PDF 文字，同一個 report_version_id），範圍是全部 4 個已發布版本（2317、2330 各第 1、2 版，都是 Agent v1 產出）。

| 版本 | 比對項目 | 網頁缺 | PDF 缺 | PDF sha256＝pdf_hash | 預覽＝下載 | 304 |
|---|---|---|---|---|---|---|
| 2317 第 1 版（舊版） | 62 | 0 | 0 | ✅ | ✅ | ✅ |
| 2317 第 2 版 | 61 | 0 | 0 | ✅ | ✅ | ✅ |
| 2330 第 1 版（舊版） | 74 | 0 | 0 | ✅ | ✅ | ✅ |
| 2330 第 2 版 | 73 | 0 | 0 | ✅ | ✅ | ✅ |

11/18（W10 修正部署前）網頁缺 2–3 項，現在 0 項，表示 W10 的網頁區塊已在 Render 生效。明細：`reports/v12-consistency-w12-render.md`。

## 五、未核准版本不公開

| 檢查 | 結果 | 證據 |
|---|---|---|
| 公開清單只列已發布版本 | ✅ | `tests/test_research_ui.py`（草稿不出現在公開清單） |
| 不存在或未核准的版本 | ✅ 拿不到內容（平常 404；版本庫故障時 500，修後 503） | Render 12/02 13:37 實測；`tests/test_w12_store_down.py` |
| 不能從公開頁啟動研究 | ✅ MOCK 送出 403、研究 API 401；「送出研究」按鈕停用並說明原因 | Render 實測；`S01-research-entry-1440.jpg` |
| 2454 | 未發布，網站上只有 FIXTURE（標「測試資料」） | 決策 43 |

## 六、錯誤狀態

| 狀況 | 畫面 | 證據 |
|---|---|---|
| 伺服器剛喚醒（冷啟動約 50 秒） | 6 秒後顯示「伺服器回應較慢（剛喚醒或正在產生 PDF），請稍候…」 | `ui/v12-final-read-only-click-check.json` `slow_server` |
| 503 | 「讀取失敗…5 秒後自動重試」＋「立即重試」，恢復後自動接上 | 同上 |
| 找不到報告 | 「找不到這份已發布報告（未核准版本不公開）」 | `static/research.js` openReport |
| 找不到 job／回放 | 「找不到這個 job」 | W09 `design/w09/ui-probe.json` |
| 來源找不到 | 「快照中沒有這個來源片段 →『無來源』。引用它的主張不能當作事實。」 | W11 邊界檢查 |
| 版本庫連不上 | 第三節（修後） | `tests/test_w12_store_down.py` |
| 網址失效 | 抽屜仍顯示保存段落與 hash，並說明原始網址可能失效 | `design/w11/W11-dead_url-drawer-390.png` |

## 七、還沒完成

| 項目 | 原因 | 需要誰 |
|---|---|---|
| 本分支合併部署 | 部署是組長權限 | 組長 |
| 第 3 份 PDF（2454） | 尚未發布 | 組長決定（決策 43） |
| 確認版本庫為什麼停擺、展示前會不會再發生 | A 沒有 Supabase 後台權限 | 組長 |
