# 重現檢查（W12-D，初稿 v0.2）

- 負責：D（吳維彬）｜日期：2026-12-04｜對應 main `a5aa733`（12/04）與 `38a8df2`（12/06 重跑）
- 目的：確認固定輸入得到固定輸出，且不需金鑰、不呼叫模型。

## 已確認（本次實際執行）

| 檢查 | 結果 |
|---|---|
| 同一份 main 上 `build_forward_manifest.py` 重算 | 與 `evaluation/v12-forward-manifest.csv` 逐位元相同（9 列） |
| 凍結 `build_freeze.py --verify --strict` | 一致，cases_digest 98af84030d45 |
| `check_cases.py`、`check_sources.py`、`verify_fact_sheet.py` | 都通過，錯誤 0 |
| B 交接包 manifest 90 筆雜湊（38a8df2） | 90／90 一致，0 不符、0 缺檔 |
| 全套離線 pytest | a5aa733：572 passed；38a8df2：575 passed |
| 前瞻報酬 forward_eval.py 同輸入重跑 | 輸出逐位元相同（9 列） |
| 網路／金鑰／LLM | 都沒用到 |

## 未確認（原因）

| 項目 | 原因 |
|---|---|
| 原始紀錄重算 metrics、與正式結果一致 | 等 6 處評分差異裁決（決策 57）；裁決前不算各模式數字 |
| 27 個 FinMind 原始檔 | 不進 git，我這邊沒有；5 個股價檔由組長端核對 5／5（決策 55），其餘 22 個在 B 電腦 |
| 前瞻 D20 的第 3 批 | 12/11 收盤才可得，記 NA |
| `plots-final-v1/` | 未製作：正式結果圖需要揭曉後的核准 CSV；現在不啟用，不造圖 |

## 命令記錄

詳見 `evaluation/v12-final-regression.md` 第二、三節。
