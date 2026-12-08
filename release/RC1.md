# V1.2 發布候選版 RC1（W12-L）

- 整理：組長端｜日期：2026-12-07（台北）｜狀態：初稿，待 A、D 技術交叉檢查，組長定案
- 原定 12/04 鎖定；等 PR #62–#65 合併與評分裁決完成（決策 60），12/07 才鎖。
- 全驗收清單：`release/acceptance-checklist.md`；交接：`handoff/v12-release-checklist.md`

## 一、RC1 是哪一版

| 項目 | 內容 |
|---|---|
| RC1 commit | `6ca20af`（main，2026-12-07） |
| 網站程式最後一次變動 | `9a37d67`（12/02，PR #59 一起上線）。之後到 RC1 只改文件、評估資料、測試與腳本，網站程式、`render.yaml`、`requirements.txt` 都沒變 |
| 線上網站 | https://fintech-agent-di0z.onrender.com 。12/07 未登入核對：`static/research.js`、`static/research.css` 的 sha256 與 RC1 相同；公開清單 6 筆＝3 份 LIVE 最新版（2317 第 2 版、2330 第 2 版、2454 第 1 版）＋3 份 FIXTURE（沒有 PDF） |
| 已發布 PDF | 3 份最新版的 pdf_hash：2317 `78194ccbac0e…`、2330 `6376cd32d772…`、2454 `2e3e67281cdc…`；原檔在 `deliverables/final-pdfs/`（A，12/06） |
| Agent 版本 | 鎖定紀錄 `release/eval-version.json`：Agent v2（researcher-v1.2.5／reviewer-v1.2.2，gemini-3.5-flash-lite）。前瞻第 1、2 批與 2317、2330 的報告是 Agent v1（`handoff/agent-version-changes.md`） |

**RC1 之後的規則**
- 只改文件、簡報、論文與評估資料。網站與 Agent 程式、`render.yaml`、`requirements*.txt` 不改；必須改時，跑完全部測試、重新核對線上，另記 RC2。
- 凍結檔照 AGENTS.md 第六節，到組長宣布結束前不改。
- Render 在 main 每次有 commit 都會重新部署；只改文件的 commit 不影響網站內容。

## 二、部署設定（`render.yaml`）

| 項目 | 設定 |
|---|---|
| 服務 | Render Web Service `fintech-agent`，Python，方案 free（512 MB） |
| 建置 | `pip install -r requirements.txt` |
| 啟動 | `gunicorn web_app:app --workers 1 --timeout 120` |
| 部署方式 | main 有新 commit 自動部署 |
| 環境變數 | 只記名稱、不記值，清單見 `handoff/deployment-v1.md` 第三節。Render 不設 Gemini 金鑰（決策第 12 節），線上不能啟動新研究 |

## 三、RC1 的測試與檢查（12/07 組長端實際執行）

| # | 命令或方法 | 結果 |
|---|---|---|
| 1 | `.venv/bin/python -m pytest -q` | 577 passed |
| 2 | `.venv/bin/python scripts/build_freeze.py --verify --strict` | 凍結紀錄一致（cases-v1，cases_digest 98af84030d45） |
| 3 | `.venv/bin/python scripts/check_cases.py` | 開發集 10 案、保留集 20 案、關係 2 條；錯誤 0 |
| 4 | `.venv/bin/python scripts/check_sources.py` | 35 列；錯誤 0 |
| 5 | `.venv/bin/python scripts/verify_fact_sheet.py` | 全部數字與 fact sheet 一致 |
| 6 | 線上核對（未登入、只讀） | 靜態檔與 RC1 相同；3 份 LIVE 的 PDF 狀態都是 published |
| 7 | 憑證掃描：`git grep` 掃 RC1 全部檔案，`git log -p` 掃完整歷史；只數筆數，不印內容 | RC1 的檔案沒有金鑰，也沒有追蹤任何 `.env`。歷史裡有一組免費的 FinMind token（4 月加入、5 月刪除），組長判定不需處理 |

D 12/06 在雲端 Linux 另跑一次（38a8df2）：575 passed、邊界與攻擊案例分組回歸都通過（`evaluation/v12-final-regression.md`）。

**沒有執行**
- 瀏覽器邊界檢查（`scripts/w11_edge_check.py`）：RC1 沒有重跑。網站程式 12/02 後沒變，沿用 A 的紀錄（`ui/v12-edge-check.json`、`design/final-web-pdf-acceptance.md`）。
- 負載測試（E07）：依組長決定維持免費版，不做 2GB 實測。
- 真實模型執行：RC1 不重跑；沿用正式 60 run 與示範紀錄（決策 34、56）。

## 四、回滾與備份

- **網站回滾**：Render 後台 Events 選上一個成功的部署 →「Rollback」（`handoff/deployment-v1.md` 第五節）。Render 每次 commit 都會部署，回滾前先記下目前線上的 commit。也可以 `git revert` 後推上 main，讓 Render 自動部署。
- **資料庫**：`report_versions` 有回滾 SQL（`supabase_migrations/20261028_report_versions_store_rollback.sql`），只在測試專案演練過。已發布版本不能覆寫，網站回滾不會改到報告資料。
- **備份還原演練**：`handoff/backup-restore-log.md`（11/02、11/09、12/02；12/02 2454 發布後的備份還原核對 19 項 PASS）。
- 正式網站不另外演練回滾（組長 12/07）。

## 五、還沒完成的

| 項目 | 狀況 | 需要誰 |
|---|---|---|
| 各模式指標 | 裁決完成（決策 60），等 D 算（W11-D） | D |
| F06 小型 2D 關聯圖 | 延後，沒有上線，不驗收 | — |

組長 12/07 決定不再處理（決策 61）：2GB 實測與負載測試（維持免費版）、正式網站回滾演練、容量 80% 停止線（只採原則）、歷史裡的免費 FinMind token、12/02 停擺原因的寫法。

## 六、簽核

- A 技術交叉檢查：＿＿＿＿（日期：＿＿）
- D 技術交叉檢查：D 已核對（12/08 群組回覆：負責的 N01、N04、N07、E02–E05、E09、E10 都對過；重跑測試 577 passed、凍結一致；N04 確認通過）（日期：2026-12-08）
- 組長定案：＿＿＿＿（日期：＿＿）
