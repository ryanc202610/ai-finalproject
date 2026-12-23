# 健身器材選購客服 AI Agent 專案指引

- 專案目標與範圍見 `spec.md`；先維持可離線演示的單人 MVP。
- Python/FastAPI，商品與政策知識放在 `data/`；答案要附來源，不確定時明確表示資料不足。
- Agent 工具限唯讀搜尋；任何訂單、付款、退貨核准或醫療建議都不得執行，需轉人工／專業人員。
- 變更後執行 `python -m pytest -q`；Harness 驗證使用 `py .harness/harness.py verify`（需安裝 Python）。
- 不提交 `.env`、憑證、個資或真實客戶資料；保持依賴精簡。
