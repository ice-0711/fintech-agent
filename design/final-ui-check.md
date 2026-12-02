# W11-A｜桌面／手機最終介面測試

- 負責：A（陳柏臣）｜測試日期：2026-12-02（台北）｜驗收人：組長
- 分支：`codex/W11-W12-A`（基於 main f6ce6b5）
- Render：https://fintech-agent-di0z.onrender.com/research（擷取時為合併本分支之前的版本）
- 本機：`gunicorn scripts.w08_counted_wsgi:app --workers 1`（與 Render 相同設定，另外計數模型呼叫與對外連線），`RESEARCH_UI_MOCK=1`，報告庫用 `scripts/w07_demo_store.py` 載入的 W07 MOCK 驗收版本
- 相關：修前／修後 `ui/v12-polish-results.md`；最終截圖 `screenshots/S01-S06-final/`；W12 網站與 PDF 驗收 `design/final-web-pdf-acceptance.md`

## 一、五點重述

| 項目 | 內容 |
|---|---|
| 目標 | 修掉不影響實驗內容的顯示問題，完成桌面／手機最終測試，交 S01–S06 最終截圖與可播放軌跡 |
| 既有狀態 | W09 已過 job 恢復、PDF、手機版面檢查；W10 已做網頁與 PDF 一致性；11/17 起正式實驗期間鎖檔 |
| 輸入 | W10 回歸結果、Render 現況、`research_ui/replays.py` 的三條示範路徑 |
| 交付 | 本文件、`screenshots/S01-S06-final/`（含 README）、`ui/v12-polish-results.md`、`ui/v12-edge-check.json`、`design/w11/` |
| 驗收人 | 組長 |

## 二、驗收項目

| 驗收項目 | 結果 | 證據 |
|---|---|---|
| 版本標示一致 | ✅ 回放頁標「Agent v2」＋紀錄日期＋prompt 版本；已發布報告標報告版本號與「Agent v1 產出」；同一張圖不混放 v1、v2 | `screenshots/S01-S06-final/README.md` 版本欄；S02、S03、S05 截圖上方說明框 |
| 不足案例不隱藏 | ✅ CASE-15 資料不足照實顯示：停止原因、insufficient 草稿、未知事項；「核准發布」不能按 | `S05-insufficient-*` 三張 |
| 沒有新功能分支 | ✅ 只有 `codex/W11-W12-A` 一個分支，內容都是顯示修正、錯誤提示與測試 | `git log origin/main..codex/W11-W12-A` |
| 手機清單與下載可用 | ✅（本機）390 寬開 4 份報告各 5 次、PDF 下載 2 次（開頭 `%PDF-`）、來源抽屜可開、按鈕沒被遮住。Render 12/02 14:17 再測：報告、PDF 預覽與下載、來源抽屜都正常（13:33–14:16 曾因版本庫故障打不開，第四節）。實機：iPhone 16／Safari／4G 於 14:38–14:41 開清單、報告、來源抽屜、PDF 都正常（`ui/v12-final-checks.md` 第四節） | `ui/v12-final-read-only-click-check.json` |
| 沒有自動分析副作用 | ✅ 開頁、切換三檔 15 次、開報告 20 次、下載 PDF、開抽屜：伺服器的模型呼叫、模型 client 建立、Gemini adapter、完整財報抓取、對外連線計數全部 0；沒有任何 POST | 同上 `server_counters_delta`、`posts_or_analyze` |

## 三、桌面與手機測試

| 項目 | 1440 | 390 | 360 | 證據 |
|---|---|---|---|---|
| 清單、報告、抽屜沒有水平溢出 | ✅ | ✅ | ✅ | `ui/v12-edge-check.json`（15 次 0 溢出） |
| 長公司名稱、長網址 | ✅ 換行 | ✅ 換行 | ✅ 換行 | `design/w11/W11-long_name-*` |
| 多來源（14 個） | ✅ | ✅ | ✅ | `design/w11/W11-many_sources-*` |
| 缺值顯示 NA 與原因 | ✅ | ✅ | ✅ | `design/w11/W11-missing_values-*` |
| 網址失效時仍有保存段落 | ✅ | ✅ | ✅ | `design/w11/W11-dead_url-*` |
| PDF 按鈕沒被遮住 | ✅ | ✅（高 40 px） | ✅ | 同上；W10 已量按鈕高度 |
| 慢伺服器／503 | ✅ 6 秒後顯示「伺服器回應較慢…」，503 後 5 秒自動重試並恢復 | — | — | `ui/v12-final-read-only-click-check.json` `slow_server` |
| 版本庫連不上 | ✅（修後，本機）清單上方說明＋重新讀取；報告／PDF／抽屜回 503 並寫原因 | ✅ | — | `screenshots/w12/w12-fix-local-*` |

## 四、Render 版本庫故障（12/02 13:33–14:16，已恢復）

13:33–14:16 Render 上的報告版本庫（Supabase 測試專案）連不上，已發布報告、PDF、來源抽屜都打不開；回放與 2454 同業比較正常。14:16 恢復。這是帳號／基礎設施問題，要組長處理；A 這邊做的是讓網站把狀況講清楚（第二節第 5 項）。完整紀錄在 `design/final-web-pdf-acceptance.md` 第三節。

S01、S02、S03、S05 在故障期間拍（回放不受影響）；S04、S06 在 14:22–14:25 恢復後重拍。

## 五、沒做的

W11 範圍內沒有未完成項目。S04、S06 已重拍，手機實機已補做（下載存檔只截到 Safari 開啟畫面，見 `ui/v12-final-checks.md` 第四節第 6 項）。本分支的顯示修正要組長合併部署後才會出現在 Render。
