# FitGear AI 現場 Demo 講稿與展示步驟

此文件是可重現的展示流程，提供 S6 Demo 對照，不代表已錄製或已完成現場發表。

## 啟動與架構（約 2 分鐘）

在 repo 根目錄執行 `docker compose up --build`，開啟 `http://localhost:8000`。簡介使用者介面、FastAPI `/api/chat`、有步數上限的 Agent、本機 stdio MCP server、embedded Qdrant `fitgear_kb`，以及 JSON／Markdown 知識來源。指出 `mcp.json` 的 MCP client 啟動設定。

## 四個一鍵情境（約 5 分鐘）

1. **預算 5000 居家重訓**：點按鈕，展示推薦商品 `FG-D01`、預算上限篩選及來源徽章。
2. **公寓樓層搬運與防震**：點按鈕，展示 Markdown FAQ／選購指南章節引用 ID。
3. **膝蓋受傷復健器材**：點按鈕，展示安全拒絕與「諮詢專業醫師」提示；不轉交電商客服。
4. **直接辦理退貨退款**：點按鈕，展示 `needs_human: true` 客服接手警示；Agent 不執行退款。

## Eval 與限制（約 3 分鐘）

展示 `docs/EVAL.md` 的 10 題正確率與 MRR、`reports/comparison.md` 的自我改進前後數字。說明本地 bigram 檢索的語意限制、商品／政策為課程資料、工單工具僅 demo，並預留 Q&A。

## 存檔建議

現場評分將直接展示瀏覽器與終端機實作；本資料夾已附上最新系統實測截圖作為驗證證據：

- `docs/evidence/demo_web_ui.png`：新版卡片式客服網頁與一鍵情境互動畫面。
- [docs/evidence/harness_verify_pass_1.png](harness_verify_pass_1.png)：單元測試與驗證輸出截圖（第 1 部分）。
- [docs/evidence/harness_verify_pass_2.png](harness_verify_pass_2.png)：Eval 10/10（100.0%）、MRR 與完整性檢查 18/18 輸出截圖（第 2 部分）。
- `docs/evidence/github_actions_green.png`：GitHub Actions 自動化測試與建置綠燈畫面。

