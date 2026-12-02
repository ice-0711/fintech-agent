# W11-A｜v12 介面修飾結果（修前／修後）

- 負責：A（陳柏臣）｜日期：2026-12-02（台北）｜驗收人：組長
- 分支：`codex/W11-W12-A`（基於 main f6ce6b5），**沒有開新功能分支**；程式 commit d61ea89（W11 顯示修正）、57cad2c 與 097f42c（W12 錯誤狀態，見 `design/final-web-pdf-acceptance.md`）
- 範圍：只改顯示，不改實驗內容。沒有碰 AGENTS.md 第六節列的檔案（`agents/`、`data/`、`fixtures/`、評分規則、`dcf_model.py` 等）；`python scripts/build_freeze.py --verify --strict` 顯示「凍結紀錄一致（cases-v1，cases_digest 98af84030d45）」

## 一、改了什麼

| # | 問題（修前） | 修後 | 檔案 | 測試 |
|---|---|---|---|---|
| 1 | 很長、沒有空格的字串（來源網址、版本 ID）在報告區和來源抽屜裡超出框線，被切掉一截 | 這些欄位改成可在任何位置換行（`overflow-wrap: anywhere`），整串都看得到 | `static/research.css` | `test_long_unbroken_text_wraps_in_report_lists_and_drawer`；瀏覽器檢查見第二節 |
| 2 | FIXTURE 測試資料只有小標籤，第一次看的人可能以為是研究結果 | 卡片與報告上多一句「測試資料（FIXTURE）：用來測介面，不是 Agent 的研究結果，也沒有 PDF。」 | `static/research.js` | `test_fixture_rows_say_in_words_that_they_are_test_data` |
| 3 | 來源抽屜沒說明原始網址可能失效 | 註腳改為：片段取自不可變快照，原始網址可能已移動或失效，內容以保存的段落與 hash 為準；MOPS 連結多為查詢頁 | `static/research.js` | `test_source_url_note_says_the_snapshot_paragraph_is_what_counts`；第二節「網址失效」 |
| 4 | 找不到片段時的原因寫「obs-*」等內部用語 | 改為「快照中找不到這個片段，或它在資料截止之後才可得」 | `research_ui/report_data.py` | `test_unresolved_fragment_reason_no_longer_mentions_obs` |
| 5 | 報告版本庫連不上時，網站回「伺服器回應非 JSON（HTTP 500）」，清單看起來像報告被撤下 | 回 503 並寫明「報告版本庫暫時連不上…報告沒有被撤下」，清單上方有提示與「重新讀取」；FIXTURE 的 PDF 照常回 404 | `research_ui/__init__.py`、`static/research.js` | `tests/test_w12_store_down.py`（7 項） |

第 5 項是 12/02 在 Render 實際遇到的狀況，細節在 `design/final-web-pdf-acceptance.md` 第三節。

## 二、邊界情境（只改瀏覽器收到的資料，不動伺服器資料）

`scripts/w11_edge_check.py` 用 Playwright 開本機網站（W07 MOCK 驗收版本），在瀏覽器端改寫 API 回應來造出四種情境，每種在 360、390、1440 寬各跑一次，加上未改寫的基準，共 15 次。結果 `ui/v12-edge-check.json`，截圖 `design/w11/`。

| 情境 | 怎麼造 | 結果 |
|---|---|---|
| 長公司名稱 | 公司名 60 多字（中英混合）、來源網址 300 多字沒有空格 | 名稱與網址都換行顯示，沒有超出畫面（`W11-long_name-drawer-390.png`） |
| 多來源 | 一個主張 14 個來源，每 4 個有 1 個找不到片段 | 來源按鈕自動換行；找不到的標成缺漏樣式；抽屜照常開 |
| 缺值 | 收盤價、DCF、季度數字、可得時間設為空 | 估值寫「無法比較：缺少可用的收盤價」；表格顯示 NA，不顯示 0、undefined、NaN、null（`W11-missing_values-report-390.png`） |
| 網址失效 | 來源網址改成不存在的位址 | 抽屜仍顯示保存的段落與 hash，並寫明原始網址可能已失效 |

| 檢查（15 次合計） | 結果 |
|---|---|
| 頁面出現水平捲動 | 0 |
| 元素超出畫面（表格在自己的捲動框內不算） | 0 |
| 畫面上出現 undefined／NaN／null | 0 |
| 抽屜沒有保存段落 | 0 |
| PDF 按鈕被遮住 | 0 |
| 非 GET 請求（會改資料或啟動分析的請求） | 0 |
| 頁面 JavaScript 錯誤 | 0 |

## 三、測試

- `python3 -m pytest -q`：566 passed（main f6ce6b5 為 555；新增 `tests/test_w11_ui.py` 4 項、`tests/test_w12_store_down.py` 7 項）
- 凍結檢查：凍結紀錄一致

## 四、沒做的

- 手機實機測試：12/02 已用 iPhone 16／Safari／4G 補做，結果在 `ui/v12-final-checks.md` 第四節。測的是 Render 目前上線版本，本分支的顯示修正要部署後才會在手機上出現。
- Render 上的修後畫面：本分支還沒合併部署；第 5 項的修後截圖是本機（`screenshots/w12/w12-fix-local-*`）。
