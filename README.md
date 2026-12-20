# FitGear AI 選購助手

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
