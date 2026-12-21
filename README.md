# FitGear AI 選購助手

## 系統架構與評分證據

一行啟動：`docker compose up --build`（停止：`docker compose down`）。

```text
Browser/API -> FastAPI -> bounded Agent (MAX_STEPS) -> local stdio MCP client
                                            -> app/mcp_server.py <- mcp.json
MCP read-only tools -> embedded Qdrant fitgear_kb -> JSON + Markdown section chunks
                                  Chinese bigram feature vectors + metadata filters
MCP handoff tool -> requires FITGEAR_HANDOFF_TOKEN and explicit confirmation
```

向量檢索預設使用 embedded Qdrant local mode 儲存中文 bigram feature vectors，collection 為 `fitgear_kb`；不需要網路、Ollama、外部 Qdrant 服務或 API key。`QDRANT_PATH` 可覆寫 `./qd`；Compose 使用 `/tmp/fitgear-qd`，測試 session 使用隔離暫存路徑。選用 Dashboard 展示時可設定 `QDRANT_URL`；主機直接啟動 API 可用 `http://localhost:6333`，Compose 容器連主機上的 Qdrant 通常需用 `http://host.docker.internal:6333`。CI 不設定 URL，仍走離線本地模式。Markdown 依 `##` 標題切塊並保留 doc_id／章節來源。`mcp.json` 示範 workspace client 啟動方式；Claude Desktop 可複製 server 項目並把 Python command 改成本機 `.venv\\Scripts\\python.exe` 絕對路徑。

| 評分 | 程式與證據檔案 |
|---|---|
| S1 Agent 與工具 | `app/agent.py`, `app/mcp_server.py`, `mcp.json`, `tests/test_mcp_and_retrieval.py` |
| S2 RAG 與評估 | `app/retrieval.py`, `data/`, `evals/cases.json`, `app/eval_runner.py`, `docs/EVAL.md` |
| S3 自我改進 | `reports/comparison.md`, `tests/test_improvement_comparison.py` |
| S4 容器與 CI | `sandbox/Dockerfile`, `compose.yaml`, `docker-compose.yml`, `.github/workflows/ci.yml`, `tests/test_health.py` |
| S5 文件與治理 | `AGENTS.md`, `docs/GOVERNANCE.md`, `docs/AI_USAGE.md`, `CONTRIBUTIONS.md`, `docs/evidence/validation.md` |
| S6 發表 | Demo 順序：商品推薦與來源、醫療拒絕、交易轉客服、Eval 數字；錄影或現場簡報需另存 repo。 |

## 已知限制

商品與政策是虛構資料；離線 bigram feature vectors 不具大型語言 embedding 的語意泛化能力。工單工具目前只建立 demo 回應，不連接企業工單系統；確認 token 需由安全環境注入。10 題評估集規模小，不能推論上線品質。不得輸入個資、密碼、金鑰或付款資料。

