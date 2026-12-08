# V1.2 全驗收清單（W12-L）

- 整理：組長端｜日期：2026-12-07（台北）｜對應 RC1 `6ca20af`（`release/RC1.md`）｜狀態：初稿，待 A、D 交叉檢查，組長定案
- 原則：沒通過的照實列；不新增功能；每項寫責任人、結果與證據。正式實驗的結果數字不寫在這裡，等 D 的檔案。

## 一、八件成果

| # | 成果 | 責任人 | 結果（12/07） | 證據 |
|---|---|---|---|---|
| 1 | 網站、三檔入口、季度、同業比較、收藏儀表板 | A | 通過（F06 延後） | N01–N03；`ui/v12-final-checks.md`；`design/final-web-pdf-acceptance.md` |
| 2 | Researcher／Reviewer 閉環 | 組長、D | 通過，附限制 | N07；`handoff/W06-gate-v12.md` 第 2 節；正式 60 run（決策 56） |
| 3 | 來源、動作、版本、預算、停止原因可追溯 | 組長、B | 通過 | 停止原因比對三模式各 20／20 一致（決策 50，`evaluation/formal/classification-v2.md`）；`release/eval-version.json`；B 交接包 v1.3 |
| 4 | 三份研究 PDF | A | 通過 | `deliverables/final-pdfs/` 3 份，sha256 等於版本紀錄的 pdf_hash；決策 53 |
| 5 | 30 案三模式執行與評分紀錄 | D | 執行、評分、裁決都完成；各模式指標待 D | `evaluation/formal/runs-v2.jsonl`（67 列）、兩份評分檔、`evaluation/formal/adjudication-final.csv`（決策 60） |
| 6 | 論文 20–25 頁 | C | 進行中：前瞻報酬已填（決策 59）；第五章各模式結果待 D；W13 定稿 | `docs/v12-thesis-draft.md`、`report/thesis-content-v1.docx` |
| 7 | 簡報、講稿、展示與錄影 | E | 進行中（W13 定稿與錄影） | `slides/`、`demo/` |
| 8 | 版本、設定、測試、來源交接包 | B、組長 | 進行中：B 交接包 v1.3（12/07 合併）、RC1 紀錄；W13–W14 最終交接 | `handoff/v12-data-manifest.md`、`release/RC1.md` |

## 二、F01–F06 功能

| ID | 功能 | 結果（12/07） | 證據 |
|---|---|---|---|
| F01 | 季度資料 | 通過（N01，11/06 簽核） | `handoff/v12-capability-matrix.md` F01 |
| F02 | 2454 同業比較 | 通過（N02） | 同上 F02 |
| F03 | 收藏儀表板 | 通過（N03） | 同上 F03 |
| F04 | 研究驗證 | 進行中：60 run、評分、裁決完成；9 份前瞻的 1、5 日與第 1、2 批的 20 日報酬已算（D）；第 3 批 20 日 12/11 收盤後才有；各模式指標待 D | 決策 56、59、60；`evaluation/v12-final-regression.md` |
| F05 | 網站與同版本 PDF | 通過：3 份已發布；5 個已發布版本的網頁與 PDF 比對 0 缺（A，12/06） | `design/final-web-pdf-acceptance.md`；`reports/v12-consistency-w12-render-5.md` |
| F06 | 小型 2D 關聯圖（條件式） | 延後，沒有上線，不驗收 | 決策第五節 |

## 三、N01–N08

| ID | 項目 | 責任人 | 結果 | 證據 |
|---|---|---|---|---|
| N01 | 季度／YTD／TTM 與年度相容 | B（資料）、D（驗證） | 通過：11/06 簽核；W12 回歸沒有退步（D，12/06） | `handoff/W06-gate-v12.md` 第 2 節；`evaluation/v12-final-regression.md` 第四節 |
| N02 | 同業與參照角色、五項指標、NA、可得時間 | A | 通過：11/06 簽核；A 12/02 在 Render 複驗，D 確認與簽核時一致 | `ui/v12-final-checks.md` 第一節 |
| N03 | 收藏與已發布清單、狀態與時間 | A | 通過：11/06 簽核；故障期間修正後的畫面 D 接受 | 同上 |
| N04 | 歷史可得時間、調整價格、NA 分母 | D | 通過：前瞻與保留集防護 68 項（D 12/06、12/08 重跑）；D 12/08 確認 | `tests/test_forward_guard.py`、`tests/test_forward_eval.py`；`evaluation/v12-final-regression.md` 第四節 |
| N05 | 線上 PDF 持久、手機可讀、未核准版本被拒 | A | 通過：D 12/06 簽核（手機實機 iPhone 16／iOS 26.6.1／Safari／4G） | `ui/v12-final-checks.md`；`design/final-web-pdf-acceptance.md` |
| N06 | 圖的來源、上限、2D、0 次模型呼叫（條件式） | — | 不驗收（F06 延後） | 決策第五節 |
| N07 | Researcher 選工具、Reviewer 發現矛盾後補查 | 組長、D | 通過，附限制（11/06 簽核） | `handoff/W06-gate-v12.md` 第 2 節 |
| N08 | 2GB 實測；重整與連點不啟動 job | 組長 | 通過：重整與連點不啟動 job、模型請求 0 次已實測；依組長決定維持免費版，不做 2GB 實測 | `operations/v12-resource-gate.md`；`performance/v12-read-only.json` |

## 四、E01–E10（手冊第 06 章）

| ID | 要求（摘要） | 責任人 | 結果 | 證據 |
|---|---|---|---|---|
| E01 | 示範案例在有配額時真的執行；至少一次補查後修正、一次證據不足停止；回放不能當 live | 組長 | 依決策 34 的驗收寫法通過：真實執行在組長 Mac 完成並留紀錄，展示時以標明的回放呈現；Render 研究入口不開放 | 決策 34、35；`agent/` 的執行紀錄（CASE-19 dual：補查→修正→通過） |
| E02 | 超過 8 次發送、10 次工具、2 輪補查由程式阻擋 | 組長、D | 通過（mock，45 項） | `evaluation/v12-final-regression.md` 第三節 |
| E03 | 重複送 20 次只生成 1 個 job；中斷重啟不重設預算、不重複發布 | 組長、D | 通過 | `tests/test_w08d_repeat20.py`、`tests/test_jobs_queue.py`；`evaluation/fault-and-security-w08.md` |
| E04 | 未知工具、未授權來源、假引用、prompt injection、未授權建 job 或發布一律阻擋 | D | 通過（68 項） | `tests/test_w08_safety.py` 等；`evaluation/v12-final-regression.md` 第三節 |
| E05 | 公開報告的引用都能解析、沒有未解決的 critical | 組長、B | 通過：已發布的 3 份都經覆核與來源對應；沒通過的草稿不發布（例如第 2 批 2454） | 決策 43、53；`research/forward-batch-3-audit.md` |
| E06 | 網站與 PDF 一致；桌機與手機截圖；PDF 至少三份、中文完整 | A | 通過 | `design/final-web-pdf-acceptance.md`；`reports/v12-consistency-w12-render-5.md`；`deliverables/final-pdfs/` |
| E07 | 2GB 環境 10 位唯讀訪客 5 分鐘負載測試 | 組長 | 不做：組長決定維持免費版 | `operations/v12-resource-gate.md` |
| E08 | 純讀 0 次模型；關掉 Gemini 仍能讀舊報告；故障有清楚狀態 | A、D | 通過：Render 不設 Gemini 金鑰；純讀與故障測試 61 項；12/02 版本庫停擺時網站顯示說明（PR #59） | `evaluation/v12-final-regression.md`；`design/final-web-pdf-acceptance.md` 第三節 |
| E09 | 建置與測試通過；憑證掃描沒有外洩；rollback 與備份還原演練 | 組長 | 通過：測試 577 通過、Render 部署正常、備份還原有演練、回滾程序已寫好；目前檔案沒有金鑰（歷史裡的免費 FinMind token 組長判定不需處理） | `release/RC1.md` 第三、四節；`handoff/backup-restore-log.md` |
| E10 | 20 個保留案例 × 3 模式完整記錄與評分；不承諾達到 90% | D | 記錄與評分完成（60 run 加 7 次重跑、B 與 D 盲評、決策 60 裁決）；結果待 D，照實報 | `evaluation/formal/`；決策 56、60 |

## 五、沒通過與待處理

見 `release/RC1.md` 第五節：還沒完成的只有各模式指標（D）；F06 延後不驗收。

## 六、簽核

- A 技術交叉檢查：＿＿＿＿（日期：＿＿）
- D 技術交叉檢查（含 N04 確認）：D 已核對（12/08 群組回覆：負責的 N01、N04、N07、E02–E05、E09、E10 都對過；重跑測試 577 passed、凍結一致；N04 確認通過）（日期：2026-12-08）
- 組長定案：＿＿＿＿（日期：＿＿）
