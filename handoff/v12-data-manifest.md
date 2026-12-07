# V1.2 資料交接總覽（W12-B）

- 負責：B（黃意棠）｜驗收：D 檢查財務與證據，組長合併
- 版本：w12-b-v1.3（2026-12-06；資料仍對應 main 9a37d67；11/29 初版對應 aedbac4）
- 機器讀清單：`handoff/data-manifest.json`（90 個檔與 27 個原始檔的 sha256、來源、版本、凍結狀態）
- 重現步驟：`handoff/data-reproduction.md`

## 一、五點重述

1. **目標**：把 30 案、9 份前瞻與報告用到的資料打包成新電腦找得到、核對得了的交接包，附來源、hash、授權與限制。
2. **既有狀態**：第一段凍結 10/25（cases-v1），組長修訂 2 次（11/11 股價歷史、11/13 2454 負債覆寫）；第二段 11/15 鎖定；3 批前瞻快照已凍結；正式評估 60 run 已跑完並匯出盲評。
3. **輸入**：`data/`、`fixtures/`、`research/`、案例檔、關係圖檔、`data-contract.md`、`source-register.csv`、凍結清單、B 電腦的 FinMind 原始檔。
4. **交付**：`handoff/data-manifest.json`、`handoff/data-reproduction.md`、本文件。
5. **驗收人**：D 檢查財務與證據，組長合併。

## 二、資料清單（分 10 組，共 90 個檔）

每個檔的路徑、大小、sha256、版本、產生程式都在 `handoff/data-manifest.json` 的 `groups`。

| 組 | 內容 | 檔數 | 狀態 |
|---|---|---|---|
| snapshot_30cases | 30 案凍結快照、凍結清單、TWSE 對帳 | 5 | 第一段凍結（修訂 1、2） |
| manual_inputs | MOPS 公告時間、負債覆寫、單季 EPS 對帳、FRED 總經 | 4 | 第一段凍結 |
| forward_9 | 3 份前瞻快照、12 個前瞻人工檔、3 批來源／紀錄／結果／稽核、9 份總表 | 30 | 每批只增不改 |
| cases | 開發 10＋保留 20 案、兩份案例快照、封存紀錄、cases_digest、60 run 計畫 | 9 | 第一段凍結；保留集封存 |
| schema_contracts | 資料契約 V1.10、欄位表、工具契約、fixture、來源登記 | 8 | 第一段凍結 |
| peer_graph | 同業快照、關係圖與來源 | 6 | 凍結；F06 延後 |
| reconciliation | MOPS 對帳 250 筆、事實清冊、報告稽核基準、來源稽核 | 5 | 已完成 |
| report_samples | 3 份核准報告 JSON＋PDF＋版本清單 | 7 | W07-A 驗收樣本（MOCK） |
| db_migrations | 3 個遷移、2 個回滾 | 5 | 組長執行 |
| tools_code | 讀資料的程式（第一段凍結的 4 個工具檔＋7 個檢查／產生腳本） | 11 | hash 供對照 |

不在 repo 的資料：FinMind 原始回應 27 個（B 電腦 22 個、組長端 5 個；兩邊 12/03 各自核對都相符）、114 年度年報 PDF 5 份（B 電腦的本機下載資料夾，12/03 核對 sha256 5／5 相符）、DB 與 Storage 的已發布報告（組長管理）。詳見 `data-reproduction.md` 第六節。

## 三、來源與授權

| 來源 | 用在哪 | 官方條款重點 | 本專題做法 | 狀態 |
|---|---|---|---|---|
| FinMind | 財報、股價、交易日、加權指數 | 內容僅供教育與參考，錯誤或延遲不負責（[條款](https://finmind.github.io/en/PrivacyPolicy/)） | 原始回應不進 git、不轉散布；repo 只放計算後的快照與 hash | ✅ 條款未明寫轉散布範圍，沿用較保守規則 |
| 公開資訊觀測站（MOPS） | 公告時間、EPS 對帳、負債覆寫、證據原文、年報原句 | 內容權利屬證交所或權利人；引用、轉載須註明來源、保持完整（[使用規範](https://www.twse.com.tw/zh/terms/use.html)） | 只引用原句並記頁碼與 sha256，不轉存全文 | ✅ |
| 證交所 STOCK_DAY | 股價對帳（不進快照） | 未經同意，禁止用自動化程式、爬蟲等方式下載；已授權政府資料開放平臺的資料除外（同上） | `scripts/check_prices_twse.py` 組長端 11/11 程式抓取一次 | ❌ 不在授權範圍；需要再對帳時，人工從證交所網站逐月下載，或用開放平臺上有的資料（決策 55，組長 12/03 確認；`check_prices_twse.py` 已加上沒有 `--twse-consent` 就停止的檢查） |
| FRED | CPIAUCSL、FEDFUNDS（人工輸入） | 非商業、教育、個人用途可免費使用，須註明經由 FRED 取得；有 copyright 標示的系列另有限制（[法律頁](https://fred.stlouisfed.org/legal/)） | 教育用途、註明來源 | ✅ 12/03 B 逐頁核對：CPIAUCSL（來源 U.S. Bureau of Labor Statistics）與 FEDFUNDS（來源 Board of Governors of the Federal Reserve System）的系列標籤都是「Public Domain: Citation Requested」，系列附註沒有版權聲明；頁首「Data in this graph are copyrighted…」是 FRED 每頁共用的提醒。引用照 FRED 建議格式：「來源機構, 系列名稱 [代碼], retrieved from FRED, Federal Reserve Bank of St. Louis; 系列網址」 |

**無機密資料**：B 11/29 以關鍵字（token、api key、secret、password、bearer、金鑰格式、電子郵件、手機號碼、身分證）掃描清單內全部檔案與 22 個原始檔，只出現模型用量欄位（如 `prompt_tokens`），沒有憑證或個人聯絡資料。

## 四、季度原始／派生 schema

規範以 `data-contract.md` V1.10 為準，37 個欄位見 `data/v12-field-map.csv`。

| 層 | 內容 | 規則 |
|---|---|---|
| 原始 | 損益表、現金流量表 | FinMind 回傳 YTD 累計值（`period_basis=ytd`） |
| 原始 | 資產負債表 | 存量（`instant`），不可跨期相加 |
| 原始 | 股價 | 未還原收盤價（`raw_close`），交易日 17:30 起可得 |
| 原始 | 公告時間 | MOPS 發言時間；公告時間不明時以 `captured_at` 判定，兩者都沒有就視為不可得 |
| 派生 | 單季 | 同公司、同年、同合併口徑的 YTD 差分；沒有前期就不差分 |
| 派生 | TTM | 四個連續單季加總；任一季缺或 EPS 為 `unverified` → null |
| 派生 | P/E、P/B | 同日收盤 ÷ TTM EPS／BVPS；分母非正 → NA |
| 派生 | 季營收 YoY | 本季單季 ÷ 去年同季單季 − 1；基期缺 → null |
| 派生 | FCF、淨負債 | FCF＝營業現金流 − 正值資本支出；淨負債＝計息負債 − 現金，不含租賃負債 |
| 派生 | DCF | WACC 9%、g 3%、5 年 TTM FCF 持平；FCF≤0 不適用（組長 10/21 核定） |

每筆資料必帶：期間、period_basis、available_at、幣別、單位、statement_basis、source_id、snapshot_id、content_hash。單位：金額億元、股數百萬股、EPS／BVPS／股價元（皆 TWD）。

## 五、金融數字與報告一致（2026-11-29 核對）

| 核對 | 方法 | 結果 |
|---|---|---|
| 快照 vs MOPS 原文 | `data/v12-mops-reconciliation.csv` | 250／250 一致 |
| 事實清冊 | `scripts/verify_fact_sheet.py` 由快照重算 | 全部一致（2454 DCF 975.52；同業 P/E 23.23、P/B 6.29、YoY 13.63%） |
| 3 份核准報告 JSON | B 以凍結快照與 `dcf_model` 獨立重算 data 區塊：股價、價格視窗、TTM、各季 5 欄、P/E、P/B、YoY、FCF、DCF 與 9 格敏感度、同業列、同業平均 | **183／183 一致**；2330 在同業平均排除名單；報告 6 條 fact 主張的數字都在 data 區塊內 |
| 報告檔 hash | PDF 原始位元組、JSON 標準化後 sha256 vs `reports/v12-online-pdf/manifest.json` | 3／3 相符 |
| 前瞻快照 | sha256 vs `research/forward-batch-N.json` | 3／3 相符 |
| 前瞻總表 | 重新產出 vs repo 內兩份 | 內容相同 |
| 交接清單 90 個檔 | B 電腦的檔案取回後計算 sha256，與雲端 clone 都比對清單 | 兩邊都 90／90 相符（B 電腦是 aedbac4 的內容） |

已發布的前瞻報告版本（fwd1-2317 第 1、2 版、fwd2-2330、12/02 發布的 fwd3-2454 報告第 1 版 rv-7a55db06…，Agent v2）JSON 在 DB，不在 repo。網頁、PDF、JSON 三者一致由 W10-A 核對（`reports/v12-consistency-batch1.md`）；研究數字由 B 的各批稽核核對（`research/forward-batch-N-audit.md`）。

## 六、同業組與關係圖版本

- **同業組**：`data/v12-peer-snapshot.json` v1.8-w06。主體 2454，同業 2379、3034，2330 為產業參照、不入同業平均。基準日 2026-09-30 未還原收盤，最多 4 家，0 次 LLM。
- **關係圖**：`graph-approved.json` graph-v1（10/25 核准），3 點 2 線，上限 20 點 30 線，`llm_usage=0`。
  - REL-01 2454→2330（聯發科年報 p.74）
  - REL-02 2379→2330（瑞昱年報 p.94）
  - 3034 年報沒有點名台積電，不建立關係。
  - F06 由組長 10/22 決定延後；本圖不屬 30 案輸入，不得改寫案例。

## 七、版本與回滾

| 對象 | 版本／commit | 怎麼回滾 |
|---|---|---|
| 30 案資料（第一段） | 凍結 0b260ef（10/25）；修訂 1 17935b0（11/11）；修訂 2 c8bdd2f（11/13） | 不覆寫。用 git 還原該檔，再跑 `build_freeze.py --verify`；只有組長能用 `--amend` 修訂，案例變更須另立 cases-v2 |
| prompt 與 Agent 程式（第二段） | 鎖定 11d8a5e（11/15） | 鎖定後不可修訂 |
| 前瞻快照 | 第 1 批 4f06bf8、第 2 批 1210864、第 3 批 c8bdd2f | 只增不改；凍結工具拒絕覆寫 |
| 資料庫 | `research_jobs`、`report_versions` 各有 `_rollback.sql`；`20260521` 沒有回滾檔 | 組長先在測試庫用 `scripts/apply_migration.py` 執行；B 不清正式資料 |
| 報告版本 | DB 與 Storage 只增不刪 | 舊版仍可讀 |

## 八、未完成、原因與提供人

| 項目 | 原因 | 提供人 |
|---|---|---|
| ~~5 個股價原始檔（凍結修訂 1）不在 B 電腦~~ | ✅ 組長端 12/03 核對 5／5 相符（決策 55）；原始檔照規則不進 git、不轉散布 | 組長 |
| ~~STOCK_DAY 自動抓取的授權~~ | ✅ 組長 12/03 確認：不在授權範圍；需要再對帳時，人工從證交所網站逐月下載，或用開放平臺上有的資料（決策 55） | 組長 |
| ~~FRED 兩個系列的 copyright 標示~~ | ✅ 12/03 已核對：兩個系列都是 Public Domain: Citation Requested（第三節） | B |
| ~~年報 PDF 本機位置~~ | ✅ 12/03 已登記：B 電腦的本機下載資料夾，5 個檔名同 `data/v12-capacity-and-graph-audit.md` 第二節；B 取回計算 sha256，5／5 與該節記錄相符 | B |
| ~~B 電腦全部測試~~ | ✅ 12/03 已執行：pytest 572 passed；凍結 --verify --strict 一致；交接清單 90／90、原始檔 22／22（另 5 個在組長端）、事實清冊一致（`data-reproduction.md` 第八節） | B |
| **CR 建議（未自行修改）** | `scripts/audit_report.py` 讀不懂新版報告 JSON 的巢狀欄位：把 `{value: …}` 當成空值，把同業列當主體比，把價格視窗每天都和 cutoff 收盤比，所以跑出假的 fail。建議改成依每列 ticker 與 trade_date 比對，或改用本次的重算方法 | 組長決定是否排入 |
| **CR 建議（未自行修改）** | 新增 `scripts/verify_data_manifest.py`，取代 `data-reproduction.md` 的兩行命令 | 組長決定 |

另外，`data/v12-capacity-and-graph-audit.md` 第一節記的 `data/financial-snapshots.json` 大小（55,265 bytes）是 10/31 的值，11/11 補股價歷史後變成 224,923 bytes。原文件保留不改，以本清單為準。

## 修改紀錄

| 日期 | 版本 | 內容 |
|---|---|---|
| 2026-11-29 | w12-b-v1 | B 初版：清單、來源與授權、schema、數字核對、同業與關係圖、回滾、缺口 |
| 2026-12-02 | w12-b-v1.1 | 第 3 批 2454 發布（決策紀錄第 53 節）：前瞻總表已發布改為 3，清單內 4 個檔的 hash 更新（`evaluation/source-audit-final.md`、`scripts/build_forward_manifest.py`、`research/forward-manifest-9.json`、`evaluation/v12-forward-manifest.csv`）；90 個檔重新核對 0 不符 |
| 2026-12-03 | w12-b-v1.2 | 依 D 12/03 意見補完 B 的三個待補項目：FRED 兩個系列的授權（Public Domain: Citation Requested）、年報 PDF 本機位置與 sha256 複核、B 電腦執行紀錄；依決策 55 記入組長端 5 個股價原始檔核對 5／5 相符、STOCK_DAY 不在授權範圍。清單內 90 個檔沒有變動 |
| 2026-12-06 | w12-b-v1.3 | 依組長 12/06 意見，第二節與待補表的年報 PDF 位置改寫成「B 電腦的本機下載資料夾」，不留本機絕對路徑；資料與檔案清單不變 |
