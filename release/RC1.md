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
| 7 | 憑證掃描：`git grep` 掃 RC1 全部檔案，`git log -p` 掃完整歷史；只數筆數，不印內容 | RC1 的檔案：沒有金鑰（命中的 1 個檔是說明文字裡的「你的token」佔位字）；沒有追蹤任何 `.env`。歷史：1 組 FinMind API token（2026-04-04 加進 `valuation_agent/data_fetcher.py`，2026-05-21 刪除）還留在公開的 git 歷史，處理見第五節 |

D 12/06 在雲端 Linux 另跑一次（38a8df2）：575 passed、邊界與攻擊案例分組回歸都通過（`evaluation/v12-final-regression.md`）。

**沒有執行**
- 瀏覽器邊界檢查（`scripts/w11_edge_check.py`）：RC1 沒有重跑。網站程式 12/02 後沒變，沿用 A 的紀錄（`ui/v12-edge-check.json`、`design/final-web-pdf-acceptance.md`）。
- 負載測試（E07）：2GB 沒有開通，沒做。
- 真實模型執行：RC1 不重跑；沿用正式 60 run 與示範紀錄（決策 34、56）。

## 四、回滾與備份

- **網站回滾**：Render 後台 Events 選上一個成功的部署 →「Rollback」（`handoff/deployment-v1.md` 第五節）。Render 每次 commit 都會部署，回滾前先記下目前線上的 commit。也可以 `git revert` 後推上 main，讓 Render 自動部署。
- **資料庫**：`report_versions` 有回滾 SQL（`supabase_migrations/20261028_report_versions_store_rollback.sql`），只在測試專案演練過。已發布版本不能覆寫，網站回滾不會改到報告資料。
- **備份還原演練**：`handoff/backup-restore-log.md`（11/02、11/09、12/02；12/02 2454 發布後的備份還原核對 19 項 PASS）。
- **沒做**：在正式網站實際按一次 Rollback 再還原。這要組長的 Render 帳號，要不要演練由組長決定。

## 五、沒通過與待處理（如實列）

| 項目 | 狀況 | 需要誰 |
|---|---|---|
| FinMind token 留在 git 歷史 | repo 是公開的，4 月那個 commit 的 token 現在還看得到 | 組長：到 FinMind 重新產生 token、讓舊的失效，再更新本機 `.env`。最後另建的乾淨 repo 不帶歷史 |
| 2GB 實測與負載測試（N08、E07） | 2GB 沒開通，未實測 | 組長決定方案 |
| 正式網站回滾演練 | 未做 | 組長決定 |
| 容量 80% 停止線 | 未實作（決策第 11 節只採原則） | 組長決定 |
| 各模式指標 | 裁決完成（決策 60），等 D 算（W11-D） | D |
| 12/02 版本庫停擺的寫法 | `design/final-web-pdf-acceptance.md` 寫成「Supabase 自動暫停、屬已知狀況」，沒有根據，待 A 改成原因未查明 | A |
| F06 小型 2D 關聯圖 | 延後，沒有上線，不驗收 | — |

## 六、簽核

- A 技術交叉檢查：＿＿＿＿（日期：＿＿）
- D 技術交叉檢查：＿＿＿＿（日期：＿＿）
- 組長定案：＿＿＿＿（日期：＿＿）
