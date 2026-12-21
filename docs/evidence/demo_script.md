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

現場評分可展示瀏覽器和終端機；線上發表可將影片或投影片輸出放在本資料夾，並在此列出實際檔名。當前 repo 尚未附發表影片或截圖。
