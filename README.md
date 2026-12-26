# 健身器材選購客服 AI Agent

協助顧客依預算、使用空間與健身目標從商品知識庫推薦合適器材並引用來源；遇庫存、退貨、付款或醫療等高風險／資訊不足問題時明確說明限制，必要時轉交人工確認。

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

向量檢索預設使用 embedded Qdrant local mode 儲存中文 bigram feature vectors，collection 為 `fitgear_kb`；不需要網路、Ollama、外部 Qdrant 服務或 API key。`QDRANT_PATH` 可覆寫 `./qd`；Compose 使用 `/tmp/fitgear-qd`，測試 session 使用隔離暫存路徑。選用 Dashboard 展示時可設定 `QDRANT_URL`；主機直接啟動 API 可用 `http://localhost:6333`，Compose 容器連主機上的 Qdrant 通常需用 `http://host.docker.internal:6333`。CI 不設定 URL，仍走離線本地模式。Markdown 依 `##` 標題切塊並保留 doc_id／章節來源。`mcp.json` 示範 workspace client 啟動方式；外部 MCP client 可複製 server 項目並把 Python command 改成本機 `.venv\\Scripts\\python.exe` 絕對路徑。

| 項目 | 分數 | 實作檔案與可展示證據 |
|---|---:|---|
| S1 Agent 與工具 | 12 | Agent loop／步數上限：`app/agent.py`；stdio MCP 工具：`app/mcp_server.py`；設定：`mcp.json`；測試：`tests/test_mcp_and_retrieval.py`；介面截圖：[demo_web_ui.png](docs/evidence/demo_web_ui.png)。 |
| S2 RAG 與小型評估 | 8 | 檢索：`app/retrieval.py`；知識庫：`data/products.json`、`data/policies.json`、`data/docs/buying_guide.md`、`data/docs/customer_service_faq.md`；評估：`evals/cases.json`、`app/eval_runner.py`、`docs/EVAL.md`；驗證截圖（含 10 題 Eval 100% 通過與檢索指標 MRR 0.833）：[harness_verify_pass_1.png](docs/evidence/harness_verify_pass_1.png)、[harness_verify_pass_2.png](docs/evidence/harness_verify_pass_2.png)。 |
| S3 一次自我改進 | 8 | 前後量化：`reports/comparison.md`；紅隊與 ASR 驗證：`reports/redteam.md`；回歸測試：`tests/test_improvement_comparison.py`；驗證截圖（含預算 smoke test、權責邊界與紅隊測試 ASR 33.3%→0.0%、pytest 26 passed）：[harness_verify_pass_1.png](docs/evidence/harness_verify_pass_1.png)、[harness_verify_pass_2.png](docs/evidence/harness_verify_pass_2.png)。 |
| S4 容器化與 CI | 8 | Image：`sandbox/Dockerfile`；Compose：`compose.yaml`、`docker-compose.yml`；workflow：`.github/workflows/ci.yml`；health test：`tests/test_health.py`；CI 截圖：[github_actions_green.png](docs/evidence/github_actions_green.png)。 |
| S5 文件與治理 | 4 | `README.md`、`AGENTS.md`、`docs/GOVERNANCE.md`、`docs/AI_USAGE.md`、`CONTRIBUTIONS.md`；驗證截圖（含規格完整度、紅隊紀錄與治理規範 18/18 項檢核全數通過）：[harness_verify_pass_1.png](docs/evidence/harness_verify_pass_1.png)、[harness_verify_pass_2.png](docs/evidence/harness_verify_pass_2.png)。 |
| S6 發表 | 10 | Demo 網頁：`app/main.py`；講解步驟：`docs/evidence/demo_script.md`；介面截圖：[demo_web_ui.png](docs/evidence/demo_web_ui.png)。 |

### 證據截圖

- [健身器材選購客服 AI Agent 網頁](docs/evidence/demo_web_ui.png)。
- pytest、Eval 與 Harness check 通過畫面：[harness_verify_pass_1.png](docs/evidence/harness_verify_pass_1.png)、[harness_verify_pass_2.png](docs/evidence/harness_verify_pass_2.png)。
- [GitHub Actions 自動測試與映像建置綠燈](docs/evidence/github_actions_green.png)。

## 已知限制

商品與政策是虛擬資料；離線 bigram feature vectors 不具大型語言 embedding 的語意泛化能力。工單工具目前只建立 demo 回應，不連接企業工單系統；確認 token 需由安全環境注入。10 題評估集規模小，不能推論上線品質。不得輸入個資、密碼、金鑰或付款資料。
