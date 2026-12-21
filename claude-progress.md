# 進度紀錄

## 2026-12-21　更新分段 Harness 驗證截圖連結

- README 與 `docs/evidence/demo_script.md` 已將舊 `harness_verify_pass.png` 連結改為 `harness_verify_pass_1.png`、`harness_verify_pass_2.png`；兩檔已確認存在。
- README 移除驗證截圖的待加入文字；GitHub Actions 綠燈截圖仍標記為作者後續補入。
- 驗證：`python .harness/harness.py verify` → PASS 全部通過，26 passed，功能 14/14；lint、test、smoke 通過，附一則 deprecation warning。

## 2026-12-21　補充 README 截圖連結

- README 架構圖與 S1–S6 證據對照列出三張 Demo／驗證／CI 截圖路徑；修正表格欄位結構。
- 核對 `docs/evidence/`：`demo_web_ui.png` 存在；`harness_verify_pass.png` 與預計後補的 `github_actions_green.png` 尚未在資料夾中，README 已標明狀態。
- `docs/AI_USAGE.md`、`CONTRIBUTIONS.md` 僅確認非空，未修改；EVAL 與 demo_script 未修改。
- 驗證：`python .harness/harness.py verify` → PASS 全部通過，26 passed，功能 14/14；lint、test、smoke 通過，附一則 deprecation warning。

## 2026-12-21　補齊 README S1–S6 證據對照

- README 加上 Mermaid 使用者→FastAPI→Agent→MCP/Qdrant 架構圖，並逐項將 S1–S6 對到實際程式、測試、文件或證據路徑。
- 新增 `docs/evidence/demo_script.md`，列出四個互動 Demo 與 10 分鐘展示順序；現場發表／影片仍由作者完成。
- 核對 `docs/evidence/`：`validation.md`、`demo_script.md`；`docs/AI_USAGE.md`、`CONTRIBUTIONS.md` 存在且非空，本次未修改。
- 驗證：`python .harness/harness.py verify` → PASS 全部通過，26 passed，功能 14/14；lint、test、smoke 通過，附一則 Starlette/httpx deprecation warning。

## 2026-12-21　完成 S6 Demo 網頁與 Qdrant URL 選配

- 美化 `GET /`，新增四個一鍵 Demo 情境、來源 ID 徽章及交易人工確認提示；搬運／樓層／防震問題導向 Markdown 知識檢索。
- `app/retrieval.py` 支援 `QDRANT_URL` 遠端 Qdrant；未設定時仍使用 `QDRANT_PATH`／`./qd` embedded local。Compose 轉交可選 URL，CI 未設定時保持離線。
- 新增前端與 Qdrant client 選擇測試，保留既有 API schema。
- 驗證：`python .harness/harness.py verify` → **PASS 全部通過，26 passed，功能 14/14**；lint、test、smoke 均通過。pytest 有一則 Starlette/httpx deprecation warning。
- 留下問題：無本次功能相關問題；尚未更新 tag 或推送，依使用者安排由使用者處理。

## 2026-12-21　記錄 Qdrant 升級後 Eval 數據

- 更新 `docs/EVAL.md` 與 `docs/evidence/validation.md`：Qdrant 升級後 Eval 10/10、accuracy 100.0%、MRR 0.833；作者回報 Harness check 18/18。
- 驗證依據：Eval 與 check 結果由作者於 VS Code PowerShell 回報；Qdrant 整併後本工作階段 verify 輸出為 PASS，23 pytest passed。
- 留下問題：無本次文件更新相關問題。下一步由作者更新 v1.0 tag 並推送。

## 2026-12-21　建立電商 Markdown 知識庫並整併 Qdrant

- 新增 `data/docs/buying_guide.md`、`customer_service_faq.md`；保留商品與政策來源 ID，依 `##` 標題切塊並以 `doc_id`、section、source ID 入庫。
- `app/retrieval.py` 改為 Qdrant embedded local `fitgear_kb`，使用離線中文 bigram feature vectors、kind／價格 payload filter 與 token overlap guard；支援 `QDRANT_PATH`。`qd/` 已加入 ignore，Compose 使用容器 `/tmp/fitgear-qd`。
- 新增 Markdown chunk、來源保留、Qdrant 隔離路徑與檢索單元測試；更新 README、Eval 架構說明及 Harness sandbox build 命令。
- 驗證：`python .harness/harness.py verify` → **PASS 全部通過，23 passed，功能 14/14**；lint、test、smoke 均通過。pytest 有一則 Starlette/httpx deprecation warning。
- 留下：Qdrant 升級後的新 Eval 10 題數字尚未由作者重跑；文件保留升級前 10/10、MRR 0.917 作為歷史值。下一步由作者執行 Eval 與 baseline，確認新索引排名。

最新的紀錄放最上面。每個 Session 收工前加一段：日期、完成的項目、驗證方式（附指令）、留下的問題。

## 2026-12-20　建立 Harness

- 用 harness-kit 建立規格、狀態檔、驗證與安全設定。
- 下一步：補完 spec.md，執行 Initializer 產生 feature_list.json，再 `python3 .harness/harness.py baseline`。
