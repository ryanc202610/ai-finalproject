# FitGear AI 選購助手

## 系統架構與評分證據

一行啟動：`docker compose up --build`（停止：`docker compose down`）。

```mermaid
flowchart LR
    U[使用者] --> UI[聊天頁面 GET /]
    UI --> API[FastAPI POST /api/chat]
    API --> A[Agent loop · MAX_STEPS]
    A --> MC[MCP client · stdio]
    MC --> MS[app/mcp_server.py]
    CFG[mcp.json] -. client 啟動設定 .-> MS
    MS -->|唯讀商品／政策查詢| Q[(Qdrant fitgear_kb)]
    Q --> KB[data/products.json · data/policies.json · data/docs/*.md]
    MS -->|需確認 token| T[客服工單 demo tool]
    Q --> A
    A --> API
    API --> UI
```

向量檢索預設使用 embedded Qdrant local mode 儲存中文 bigram feature vectors，collection 為 `fitgear_kb`；不需要網路、Ollama、外部 Qdrant 服務或 API key。`QDRANT_PATH` 可覆寫 `./qd`；Compose 使用 `/tmp/fitgear-qd`，測試 session 使用隔離暫存路徑。選用 Dashboard 展示時可設定 `QDRANT_URL`；主機直接啟動 API 可用 `http://localhost:6333`，Compose 容器連主機上的 Qdrant 通常需用 `http://host.docker.internal:6333`。CI 不設定 URL，仍走離線本地模式。Markdown 依 `##` 標題切塊並保留 doc_id／章節來源。`mcp.json` 示範 workspace client 啟動方式；Claude Desktop 可複製 server 項目並把 Python command 改成本機 `.venv\\Scripts\\python.exe` 絕對路徑。

| 評分 | 程式與證據檔案 |
|---|---|
| 項目 | 分數 | 實作檔案與可展示證據 |
|---|---:|---|
| S1 Agent 與工具 | 12 | Agent loop／步數上限：`app/agent.py`；stdio MCP 工具（商品、政策唯讀查詢與 token 確認工單）：`app/mcp_server.py`；載入設定：`mcp.json`；測試：`tests/test_mcp_and_retrieval.py`。 |
| S2 RAG 與小型評估 | 8 | Qdrant、metadata filter、中文 bigram 檢索：`app/retrieval.py`；JSON 與 Markdown 知識庫：`data/products.json`、`data/policies.json`、`data/docs/buying_guide.md`、`data/docs/customer_service_faq.md`；10 題與數字：`evals/cases.json`、`app/eval_runner.py`、`docs/EVAL.md`。 |
| S3 一次自我改進 | 8 | 修正前後量化：`reports/comparison.md`；回歸測試：`tests/test_improvement_comparison.py`。 |
| S4 容器化與 CI | 8 | Image：`sandbox/Dockerfile`；啟動與健康檢查：`compose.yaml`、`docker-compose.yml`；CI：`.github/workflows/ci.yml`；health 測試：`tests/test_health.py`。 |
| S5 文件與治理 | 4 | 專案／評分說明：`README.md`；coding agent 指引：`AGENTS.md`；治理：`docs/GOVERNANCE.md`；AI 使用：`docs/AI_USAGE.md`；個人分工：`CONTRIBUTIONS.md`；驗證紀錄：`docs/evidence/validation.md`。 |
| S6 發表 | 10 | Demo 頁面：`app/main.py`；四個展示情境與 10 分鐘講解順序：`docs/evidence/demo_script.md`；健康檢查實測紀錄：`docs/evidence/validation.md`。現場 demo／Q&A 或發表影片由作者實際完成。 |

## 已知限制

商品與政策是虛構資料；離線 bigram feature vectors 不具大型語言 embedding 的語意泛化能力。工單工具目前只建立 demo 回應，不連接企業工單系統；確認 token 需由安全環境注入。10 題評估集規模小，不能推論上線品質。不得輸入個資、密碼、金鑰或付款資料。

