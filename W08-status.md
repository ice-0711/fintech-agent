# W08 中期狀態（W08-status）

- 任務 ID：W08-C｜整理人：C｜版本：第 5 版（2026-12-03；第 1 版經 PR #39、第 2 版經 PR #44、第 3 版經 PR #53、第 4 版經 PR #56 合併）
- 範圍：W08（2026-11-02–11-06）各人交付在 main 的情況、八件成果的證據狀態、核心凍結與未完成項。內容截至 2026-12-03 main（commit ed9a465）。
- 判定方式：只依 main 上的檔案與各檔自己標示的驗收狀態，不用完成百分比。正式文字與限制段落見 `docs/v12-limitations-midterm.md`（論文用）與 `report/limitations-v1.docx`。
- W08-C 本身逾期：原期限 11/06，實際 11/11 交件。

## 一、W08 各人交付（手冊 `16_六人84項任務.csv`）

| 任務 | 必交產物 | 在 main | 檔案自己標示的驗收狀態 | 備註 |
|---|---|---|---|---|
| W08-L 組長 | `handoff/deployment-v1.md`、`handoff/backup-restore-log.md`、`research/forward-batch-2.json`、`operations/v12-resource-gate.md` | ✅ | 驗收人：A 與 D 技術交叉檢查、組長定案 | 部署第 1–7、10 步完成；第 8 步部分（Free 看不到記憶體圖）；第 9 步未執行；第 11 步 F06 依決定延後（`deployment-v1.md` 第四節） |
| W08-A | `design/performance-w08.md`、UI 修正、`ui/v12-graph-check.md`、`performance/v12-read-only.json` | ✅ | 「驗收人：組長（尚未驗收）」 | 本機容器測試，不是 Render；提出 CR-W08-A1～A3 |
| W08-B | `data/storage-and-safety-w08.md`、`research/forward-batch-2-sources.json`、`data/v12-capacity-and-graph-audit.md` | ✅ | B 自查：80% 停止線 🟡（原則採用、程式未實作），其餘 ✅（`docs/B-W01-W09-acceptance.md`） | 驗收人：D、組長 |
| W08-C | `report/limitations-v1.docx`、`W08-status.md`、`docs/v12-limitations-midterm.md` | ✅（PR #39，11/13 合併） | B 11/14、11/17、11/24 三輪核對技術事實，意見都已修正（第 2–4 版） | 驗收人：B（技術事實）、組長（文字） |
| W08-D | `evaluation/fault-and-security-w08.md`、`evaluation/v12-load-graph-check.md` | ✅（PR #27，11/07 補交） | 檔頭「尚未驗收」；B 11/07 核對通過（`docs/B-review-W08-D.md`）；組長 11/08 合併時補註 | 全部為離線 mock；真實 DB 暫失未執行 |
| W08-E | `slides/deck-v7.pptx`、`artifact-index-w08.md`、`slides/v12-graph-and-limits.pptx` | ✅（PR #42、#50）：`artifact-index-w08.md`、`artifact-index-w08-2.md`、`v12-graph-and-limits.pptx`、`deck-v7.pptx.pdf`，放在 repo 根目錄 | — | `deck-v7` 交的是 PDF，手冊指定的可編輯 pptx 待 E 確認；簡報依 `AGENTS.md` 第五節重做（decisions 第 33 節） |

## 二、八件成果的證據狀態

同 `docs/v12-limitations-midterm.md` 第 3.1 節，這裡只列狀態與缺口，證據出處見該節。

| # | 成果 | 狀態 | 主要缺口 |
|---|---|---|---|
| 1 | 網站、三檔入口、季度、同業比較、收藏儀表板 | 核心項目已簽核（N01–N03，11/06）；手機實機 12/02 完成（iPhone 16／Safari／4G，8 項全過） | F06 延後 |
| 2 | Researcher／Reviewer 閉環 | 已簽核，附限制（N07，11/06） | 正式評估已執行完畢，待公開對照表 |
| 3 | 來源、動作、版本、預算、停止原因可追溯 | 有證據 | Agent v2 停止原因待正式評估驗證 |
| 4 | 三份研究 PDF | 達成：2317、2330（Agent v1）與 2454（12/02 發布，報告第 1 版，Agent v2）都已發布 | — |
| 5 | 30 案三模式執行與評分紀錄 | 開發集有評分紀錄；保留集 60 run 11/25 跑完，7 個供應商錯誤的 run 11/26 第一次重跑就全部跑完；D 12/02、B 12/03 交出盲評 | 公開對照表後統計 |
| 6 | 論文 20–25 頁 | 進行中（第一至六章初稿在 PR #57，第五章正式結果待 D） | 第五章結果、W13 定稿 |
| 7 | 簡報、講稿、展示與錄影 | 進行中（E 的 W08、W09 簡報已在 main） | deck-v7 的可編輯檔、W13 錄影 |
| 8 | 版本、設定、測試、來源交接包 | 進行中 | 交接包 W12–W13 |

## 三、核心凍結

| 凍結 | 狀態 |
|---|---|
| 第一段（案例、分組、資料、B 工具、D 評分規則） | 10/25 核准、10/28 D 簽核，cases_digest 98af84030d45（`data-freeze.md` 第七節） |
| 第一段修訂 1（補齊歷史股價） | 11/11 組長決定，cases_digest 不變（`data-freeze.md` 第八節、decisions 第 25 節） |
| 第一段修訂 2（前瞻第 3 批聯發科負債覆寫） | 11/13 組長端修正，cases_digest 不變；B 11/14 複核通過（`data-freeze.md` 第八節、decisions 第 32 節；B `research/forward-batch-3-audit.md` 第三節） |
| 第二段（10 支 Agent 程式、2 支 runner、2 個 prompt，共 14 個檔） | 2026-11-15 19:32 鎖定；60 run 跑完前不修改（decisions 第 41 節；`release/eval-version.json`、`handoff/v12-freeze.md`） |
| 評分規則檔 | 凍結的 `rubric-v1-final.md` 被 D 的 PR #49 修改（11/17 12:11 合併），當天 19:30 開跑前的嚴格核對停止；凍結檔還原後，當晚 19:55 手動補跑 6 run，10 天進度沒有短少；B 11/17 簽署的 v1 另存為 `rubric-v1-confirmed-1116.md`（decisions 第 45 節） |
| W06 介面凍結 | 見 `W06-freeze-minutes.md`；F06 不在凍結範圍（延後） |

## 四、未完成項與提供人

| 項目 | 提供人 | 影響哪項成果 |
|---|---|---|
| 正式評估結果（公開對照表、分類與停止原因比對、統計） | 組長、D、B | 5、6 |
| 前瞻 1、5、20 日報酬 | D | 5、6 |
| Render 實際記憶體峰值、是否升級 2GB | 組長 | 1、4 |
| 容量 80% 停止線實作 | 組長 | 8 |
| 真實資料庫暫失、20 個並行請求測試 | 組長、D | 8 |
| CR-W08-A1（舊 `/api/analyze` 無授權）、A2（PDF 峰值）、A3（核准按鈕） | 組長決定 | 1、4 |
| deck-v7 的可編輯 pptx（目前交的是 PDF） | E | 7 |

## 五、已結案的核對

- **2330 前瞻第 2 批是否已發布**（11/11 提出）：B 11/14 回覆是清單漏登，已更新 `evaluation/v12-forward-manifest.csv`：fwd2-2330 改為已發布（rv-db6b0e1b…，11/09），fwd1-2317 補記第 2 版 rv-2ed6652e…（11/09）。文稿「2317、2330 已發布」正確。
- **第一段修訂 2 的複核**（11/13 組長請 B 複核）：B 11/14 以公開資訊觀測站資產負債表核對，聯發科 114/06/30、115/03/31、115/06/30 都沒有應付公司債科目，三列覆寫正確（B `research/forward-batch-3-audit.md` 第三節）。
- **研究問題兩套**（E 11/13 提出，組長 decisions 第 33 節）：第一章改採手冊第 06 章的 RQ1–RQ3，原三項改稱「系統設計目標」（PR #45，11/16 合併）。
