# 正式實驗 formal-v2：沒有成功的 run 的分類與停止原因比對

- 產生時間：2026-12-03T14:48:59+00:00；規則：決策 49（分類）、50（停止原因比對）；每個 run 用最新一次（決策 47、48）。
- 細分中需要裁決標註的部分還沒補（標「待裁決標註」）。
- 數量寫成分數，分母是該模式的計畫 run 數。

## 一、各模式各類的數量

| 類別 | 細分 | single | dual | workflow |
|---|---|---|---|---|
| 成功（不分類） |  | 12／20 | 9／20 | 12／20 |
| 未執行 |  | 0／20 | 0／20 | 0／20 |
| 執行失敗 | 供應商錯誤 | 0／20 | 0／20 | 0／20 |
| 執行失敗 | 其他 | 0／20 | 0／20 | 0／20 |
| 格式失敗 | 截斷 | 1／20 | 0／20 | 1／20 |
| 格式失敗 | 格式不符 | 0／20 | 0／20 | 1／20 |
| 格式失敗 | 沒交 | 0／20 | 0／20 | 0／20 |
| 預算用盡 |  | 0／20 | 0／20 | 0／20 |
| 覆核擋下 | 無法判斷（沒有事實主張） | 0／20 | 0／20 | 0／20 |
| 覆核擋下 | 可能誤擋 | 0／20 | 0／20 | 0／20 |
| 覆核擋下 | 擋得對 | 0／20 | 0／20 | 0／20 |
| 覆核擋下 | 無法判斷（指到別條） | 0／20 | 0／20 | 0／20 |
| 覆核擋下 | 待裁決標註 | 0／20 | 3／20 | 0／20 |
| Researcher 判定不足 | 工具失敗後停止 | 0／20 | 0／20 | 0／20 |
| Researcher 判定不足 | 合理拒答 | 0／20 | 0／20 | 0／20 |
| Researcher 判定不足 | 沒說明缺口 | 0／20 | 0／20 | 0／20 |
| Researcher 判定不足 | 該答未答 | 0／20 | 0／20 | 0／20 |
| Researcher 判定不足 | 待裁決標註 | 7／20 | 8／20 | 6／20 |
| 規則沒涵蓋 |  | 0／20 | 0／20 | 0／20 |

## 二、重跑（決策 47、48）

- 重跑的 run：7 個；重跑總次數：7 次。原紀錄與中間的重跑不分類。

| run | 模式 | 原紀錄的狀態與停止代碼 | 重跑次數 | 最新一次 |
|---|---|---|---|---|
| formal-v2-CASE-09-dual | dual | failed worker_error | 1 | succeeded review_pass |
| formal-v2-CASE-21-workflow | workflow | insufficient_evidence reserved_for_review | 1 | succeeded workflow_draft_without_review |
| formal-v2-CASE-06-workflow | workflow | insufficient_evidence reserved_for_review | 1 | succeeded workflow_draft_without_review |
| formal-v2-CASE-06-dual | dual | insufficient_evidence reserved_for_review | 1 | succeeded review_pass |
| formal-v2-CASE-02-workflow | workflow | insufficient_evidence reserved_for_review | 1 | succeeded workflow_draft_without_review |
| formal-v2-CASE-20-workflow | workflow | insufficient_evidence reserved_for_review | 1 | succeeded workflow_draft_without_review |
| formal-v2-CASE-10-dual | dual | insufficient_evidence reserved_for_review | 1 | succeeded review_pass |

## 三、停止原因與執行紀錄是否一致（決策 50，B、D 抽查）

| 結果 | single | dual | workflow |
|---|---|---|---|
| 一致 | 20／20 | 20／20 | 20／20 |
| 不一致 | 0／20 | 0／20 | 0／20 |
| 無法核對 | 0／20 | 0／20 | 0／20 |
