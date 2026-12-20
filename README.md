# FitGear AI 選購助手

## 系統架構與評分證據

一行啟動：`docker compose up --build`（停止：`docker compose down`）。

```text
Browser/API -> FastAPI -> bounded Agent (MAX_STEPS) -> local stdio MCP client
                                            -> app/mcp_server.py <- mcp.json
MCP read-only tools -> local bigram vector retrieval -> data/*.json
MCP handoff tool -> requires FITGEAR_HANDOFF_TOKEN and explicit confirmation
```

向量檢索以中文 bigram sparse vectors、cosine similarity 和價格／文件類型 metadata filter 在本機執行，不需要網路、Ollama、Qdrant 或 API key。`mcp.json` 示範 workspace client 啟動方式；Claude Desktop 可複製 server 項目並把 Python command 改成本機 `.venv\\Scripts\\python.exe` 絕對路徑。

| 評分 | 程式與證據檔案 |
|---|---|
| S1 Agent 與工具 | `app/agent.py`, `app/mcp_server.py`, `mcp.json`, `tests/test_mcp_and_retrieval.py` |
| S2 RAG 與評估 | `app/retrieval.py`, `data/`, `evals/cases.json`, `app/eval_runner.py`, `docs/EVAL.md` |
| S3 自我改進 | `reports/comparison.md`, `tests/test_improvement_comparison.py` |
| S4 容器與 CI | `sandbox/Dockerfile`, `compose.yaml`, `docker-compose.yml`, `.github/workflows/ci.yml`, `tests/test_health.py` |
| S5 文件與治理 | `AGENTS.md`, `docs/GOVERNANCE.md`, `docs/AI_USAGE.md`, `CONTRIBUTIONS.md`, `docs/evidence/validation.md` |
| S6 發表 | Demo 順序：商品推薦與來源、醫療拒絕、交易轉客服、Eval 數字；錄影或現場簡報需另存 repo。 |

## 已知限制

商品與政策是虛構教學資料；離線 bigram cosine 是稀疏詞彙檢索，不具大型語言 embedding 的語意泛化能力。工單工具目前只建立 demo 回應，不連接企業工單系統；確認 token 需由安全環境注入。10 題評估集規模小，不能推論上線品質。不得輸入個資、密碼、金鑰或付款資料。

健身器材電商的商品諮詢 Agent：依預算、空間與訓練目標搜尋商品，以本地型錄作為 RAG 知識來源並引用商品 ID。此專案為單人課程作品，使用模擬資料，不處理真實訂單、付款或醫療建議。

## 啟動

需求：Python 3.10+、Docker Desktop。

```powershell
docker compose up --build
```

開啟 http://localhost:8000。若本機安裝 Python，可用 `python -m pip install -r requirements.txt`，再執行 `python -m uvicorn app.main:app --reload`。

## 架構

FastAPI 網頁/API → 有步數上限的 Agent loop → 商品搜尋與政策檢索工具 → 本地 JSON 型錄。危險或涉及健康判斷的請求不執行，並提示人工或專業人員。

## 評分對照

| 項目 | 實作／證據 |
|---|---|
| S1 Agent 與工具 | `app/agent.py`, `app/tools.py`，兩個工具、迴圈上限與人工確認規則 |
| S2 RAG 評估 | `data/`, `evals/cases.json`, `docs/EVAL.md` |
| S3 自我改進 | `docs/EVAL.md` 記錄同題修正前後比較 |
| S4 容器與 CI | `compose.yaml`, `.github/workflows/ci.yml` |
| S5 文件 | `docs/GOVERNANCE.md`, `docs/AI_USAGE.md`, `docs/architecture.md` |
| S6 發表 | 10 分鐘展示商品推薦、來源引用、拒答與評估 |

## 限制

商品資料為教學用虛構資料。Agent 不會下單或修改庫存；不輸入個資、帳密或付款資料。評估集是小型示範，不能代表真實客服品質。
