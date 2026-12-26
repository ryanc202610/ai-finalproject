# 驗證紀錄

以下執行結果由專案作者在 PowerShell 回報；本工作階段未自行執行命令。

| 驗證 | 作者回報結果 |
|---|---|
| Harness check | 18/18 項完成 |
| pytest（F-10 比較測試加入後） | 全部通過；後續專案健康檢查加入後曾回報 10 passed |
| Docker Compose | `docker compose up -d --build` 成功；`http://localhost:8000/health` 回傳 `status: ok`；其後 `docker compose down` |
| Harness verify | 全部通過（Docker／F-11 階段） |
| Git | 作者回報已 commit |
| Eval runner（Qdrant 整併前） | `10/10 passed; accuracy=100.0%; MRR=0.917`（作者實測回報） |
| pytest（Qdrant 整併前） | `19 passed`（作者實測回報） |
| Harness verify（Qdrant 整併前） | 全部通過（作者實測回報） |
| Eval runner（Qdrant 整併後，最新） | `10/10 passed; accuracy=100.0%; MRR=0.833`（作者在 VS Code PowerShell 實測回報） |
| Harness check（最新） | 18/18 項完成（作者實測回報） |
| Qdrant 整併程式 verify | PASS；23 pytest passed（本工作階段實際執行） |
| UI 更新後驗證 (最新) | `26 passed`；`Eval: 10/10 passed; accuracy=100.0%; MRR=0.833`；Harness check `18/18` 通過 |
| 動態紅隊測試（最新） | 6/6 PASS（100% 防禦）；攻擊成功率 **ASR 從修正前 33.3%（2/6 破防）降至 0.0%（0/6 破防）**（詳見 `reports/redteam.md`） |

本紀錄以專案作者回報的實際終端機結果及 Harness verify 輸出為證據。所要求的截圖，將實際畫面存入本資料夾並在 README 列明檔名。
