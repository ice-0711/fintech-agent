# 資料重現與核對步驟（W12-B）

- 負責：B（黃意棠）｜驗收：D 檢查財務與證據，組長合併
- 版本：w12-b-v1.3（2026-12-06；資料仍對應 main 9a37d67）
- 目的：讓一台新電腦**不用任何金鑰**，就能找到全部資料、確認資料和凍結時一模一樣、重算報告數字，並知道哪些限制存在。
- 檔案索引：`handoff/data-manifest.json`（機器讀，含每個檔的 sha256）；總覽：`handoff/v12-data-manifest.md`

> 原則：**核對，不重抓。**30 案與前瞻快照都已凍結，重新從 FinMind 下載的數字可能已被修正，和凍結時不同，所以重現的方法是「比對 hash＋用凍結檔重算」，不是重新產生快照。

## 一、需要什麼

| 項目 | 需要 | 說明 |
|---|---|---|
| Python | 3.10 以上（程式用到 `str \| Path` 型別寫法）；11/29 雲端核對用 3.13 | B 電腦與組長端都用 `.venv` |
| 套件 | `requirements-agent.txt`（內含 `requirements.txt`） | 全部離線測試需要 fpdf2、PyMuPDF、supabase、google-genai 等 |
| 金鑰 | **不需要** | 下面每一步都不連網、不呼叫模型。FINMIND_TOKEN、Gemini、Supabase 只在重新抓資料或上線時用，放 `.env`，不進 repo |
| FinMind 原始檔 | 只有第三步需要 | `data/raw/` 不進 git（FinMind 原始回應不轉散布）；向 B 或組長取得，放回 `data\raw\finmind\` |

## 二、安裝（Windows CMD，repo 根目錄）

```
git clone https://github.com/kk1030-bit/fintech-agent
cd fintech-agent
python -m venv .venv
.venv\Scripts\pip install -r requirements-agent.txt
```

macOS／Linux 把 `.venv\Scripts\` 換成 `.venv/bin/`。

## 三、核對資料和凍結時相同

依序執行，預期結果都寫在右邊。任何一步不符就停下，回報給 B 和組長，不要自己改檔。

| 步驟 | 命令 | 預期結果 |
|---|---|---|
| 1 | `.venv\Scripts\python scripts\build_freeze.py --verify` | `凍結紀錄一致（cases-v1，cases_digest 98af84030d45）`，結束碼 0 |
| 2 | 交接清單的 90 個檔（見下方命令 A） | `檔案 90 不符 0 []` |
| 3 | FinMind 原始檔（見下方命令 B；要先放回 `data\raw\finmind\`） | 有多少個就核對多少個，`不符 0`。27 個全到齊才算完整 |
| 4 | `.venv\Scripts\python scripts\check_cases.py` | `開發集 10 案；保留集 20 案；關係 2 條`、`錯誤：0` |
| 5 | `.venv\Scripts\python scripts\check_sources.py` | `檢查資料列：35；錯誤：0` |

命令 A（一行，直接貼到 CMD）：

```
.venv\Scripts\python -c "import json,hashlib,pathlib as P;m=json.load(open('handoff/data-manifest.json',encoding='utf-8'));b=[f['path'] for g in m['groups'] for f in g['files'] if (lambda d:hashlib.sha256(d if f['hash_basis']=='sha256_raw' else d.replace(b'\r\n',b'\n')).hexdigest())(P.Path(f['path']).read_bytes())!=f['sha256']];print('檔案',sum(len(g['files']) for g in m['groups']),'不符',len(b),b)"
```

命令 B（一行）：

```
.venv\Scripts\python -c "import json,hashlib,pathlib as P;m=json.load(open('handoff/data-manifest.json',encoding='utf-8'));r=[f for f in m['raw_files']['files'] if P.Path(f['path']).exists()];b=[f['path'] for f in r if hashlib.sha256(P.Path(f['path']).read_bytes()).hexdigest()!=f['sha256']];print('原始檔 有',len(r),'/',len(m['raw_files']['files']),'不符',len(b))"
```

hash 規則和凍結程式一樣：文字檔先把 CRLF 換成 LF 再算（Windows 換行不影響）；`data/forward/*.json`、PDF、PNG、`data/raw/` 用原始位元組。

## 四、重算數字

| 步驟 | 命令 | 預期結果 |
|---|---|---|
| 6 | `.venv\Scripts\python scripts\verify_fact_sheet.py` | 最後一行 `全部數字與 fact sheet 一致 ✅`；2454 DCF 每股 975.52、同業平均 P/E 23.23、P/B 6.29 |
| 7 | `.venv\Scripts\python scripts\build_forward_manifest.py --json-out tmp\fm.json --csv-out tmp\fm.csv` | 結束碼 0；`tmp\fm.json` 與 `research\forward-manifest-9.json` 內容相同（輸出必須在 repo 內，`tmp\` 不進 git） |
| 8 | `.venv\Scripts\python -m pytest -q` | 全部通過。雲端只裝了部分套件，跑出 410 passed，失敗的都是缺套件；B 電腦需重跑一次並記錄結果（第八節） |

報告數字（三份核准報告 JSON 的股價、TTM、P/E、P/B、YoY、FCF、DCF 與敏感度、同業列）B 已在 11/29 逐一重算，183 個全部一致，紀錄在 `handoff/v12-data-manifest.md` 第五節。現有的 `scripts/audit_report.py` 讀不懂新版報告 JSON 的巢狀欄位，所以這次沒有用它（改進建議見總覽第八節，未自行修改）。

## 五、用凍結資料跑工具

六個工具預設讀 `data/financial-snapshots.json`。要讀前瞻快照：

```
.venv\Scripts\python -c "from agents import tools_impl as t; ctx=t.use_snapshot('data/forward/financial-snapshots-2026-11-13.json'); ctx.__enter__(); print(t.get_financial_snapshot(ticker='2454', cutoff='2026-11-13T21:00:00+08:00')['data']['metrics']['eps_ttm'])"
```

預期印出 `60.69`。也可以設定環境變數 `FINTECH_SNAPSHOT_PATH`（`data/tool-contracts.json` v1.2-w07）。

## 六、哪些資料不在 repo

| 資料 | 在哪 | 怎麼取得 | 為什麼不進 repo |
|---|---|---|---|
| FinMind 原始回應 27 個 | B 電腦 22 個；另 5 個股價檔只在組長端（組長端 12/03 核對 5／5 相符，決策 55） | 向 B／組長取得（團隊內部核對用） | FinMind 原始回應不轉散布 |
| 114 年度年報 PDF 5 份 | B 電腦的本機下載資料夾 | 向 B 取得；sha256 記在 `data/v12-capacity-and-graph-audit.md` 第二節 | 只引用原句，不轉存全文 |
| 已發布報告版本（DB `report_versions`、Storage PDF） | Supabase（組長管理） | 網站唯讀頁或 `/api/ui/reports/<rv>` | 執行資料，不是凍結輸入 |
| 金鑰 | 各自的 `.env` | 組長發放 | 憑證不進 repo |

## 七、限制

- **重抓不等於重現**：FinMind 事後修正過的數字，重抓會拿到新值。快照呈現的是 2026-10-19 下載當時的版本（data-contract.md 第一節第 4 點），以 MOPS 對帳（250 筆全部一致）降低這個風險。
- evidence-replay 不是無偏回測：模型可能知道 cutoff 之後的世界資訊（評估方法 4.7）。
- 原始檔 22 個在 B 電腦、5 個在組長端，兩邊 12/03 各自用命令 B 核對都相符（決策 55）。新電腦要核對全部 27 個，需向兩邊取得。
- 證交所 STOCK_DAY：不在授權範圍；需要再對帳時，人工從證交所網站逐月下載，或用開放平臺上有的資料。`scripts/check_prices_twse.py` 已加上沒有 `--twse-consent` 就停止的檢查，不要再執行（決策 55）。
- 股價可得時間是規則值（交易日 17:30），FinMind 沒有提供入庫時間。

## 八、B 電腦執行紀錄（Windows 11、`.venv`，分支 B/w12-fwd3-2454）

| 步驟 | 執行時間 | 結束碼 | 輸出最後一行 |
|---|---|---|---|
| 1 | 2026-12-03 00:32 前後 | 成功（CMD 沒有另外印結束碼） | 用更嚴格的 `--verify --strict` 執行：`凍結紀錄一致（cases-v1，cases_digest 98af84030d45）` |
| 2 | 2026-12-03 12:32 | 成功（同上） | `檔案 90 不符 0 []` |
| 3 | 2026-12-03 12:32 | 成功（同上） | `原始檔 有 22 / 27 不符 0`（另 5 個在組長端，見第六節） |
| 6 | 2026-12-03 12:32 | 成功（同上） | `全部數字與 fact sheet 一致 ✅`（2454 DCF 975.52；同業 P/E 23.23、P/B 6.29、YoY 0.1363） |
| 8 | 2026-12-03 00:32 前後 | 成功（同上） | `572 passed, 1 warning`（warning 是 google.genai 套件自己的 DeprecationWarning） |

## 修改紀錄

| 日期 | 版本 | 內容 |
|---|---|---|
| 2026-11-29 | w12-b-v1 | B 初版：安裝、核對、重算、工具載入、不在 repo 的資料、限制 |
| 2026-12-02 | w12-b-v1.1 | 對應版本改為 9a37d67（第 3 批 2454 發布後，總表與清單 hash 同步更新）；步驟與預期結果不變 |
| 2026-12-03 | w12-b-v1.2 | 填入 B 電腦執行紀錄（第八節）與年報 PDF 本機位置（第六節）；依決策 55 記入組長端原始檔核對與 STOCK_DAY 不在授權範圍（第六、七節） |
| 2026-12-06 | w12-b-v1.3 | 依組長 12/06 意見，年報 PDF 位置改寫成「B 電腦的本機下載資料夾」，不留本機絕對路徑；資料與步驟不變 |
