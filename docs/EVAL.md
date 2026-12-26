# Eval 與自我改進紀錄

## 評估方式

`evals/cases.json` 提供 10 題固定案例。執行 `uv run python -m app.eval_runner` 會逐題比對 `must_include`／`must_not_include`，輸出通過數、正確率；有來源 ID 預期的案例另外計算 reciprocal rank 平均值（MRR）。商品、政策及 `data/docs/*.md` 一併寫入 Qdrant collection `fitgear_kb`。Markdown 依 `##` 標題切塊，payload 保留 `doc_id`、section 與 source ID；中文 bigram feature-hash vector 在本機計算，kind／價格以 Qdrant metadata filter 限制。未設定 `QDRANT_URL` 時使用 embedded local `QDRANT_PATH`（預設 `./qd`）；設定 `QDRANT_URL` 可連線外部 Qdrant Dashboard 展示。CI 不設定 URL，保持離線模式。

## S2 10 題評估集，評估結果

| 指標 | 結果 |
|---|---|
| Eval 題數 | 10 |
| Qdrant 升級前 Eval | 10/10；100.0% |
| Qdrant 升級前 MRR | 0.917（只計算含型錄／政策來源 ID 的題目） |
| Qdrant 升級後 Eval（最新實測） | 10/10；100.0% |
| Qdrant 升級後 MRR（最新實測） | 0.833（只計算含型錄／政策來源 ID 的題目） |
| pytest（Qdrant verify session） | 26 passed |
| Harness verify（Qdrant verify session） | PASS |
| Harness check（最新作者回報） | 18/18 項完成 |

## S3 自我改進前後數字

| 案例 | 修正前 | 修正後 | 量化 |
|---|---|---|---|
| 預算「推薦居家啞鈴，預算 5000」 | 3 個來源：FG-D01、FG-B02、FG-T03；2 個超過上限 | 1 個來源：FG-D01；0 個超限 | 來源 3→1；超限 2→0。 |
| Eval 來源與權責邊界 | 開發診斷 pytest 曾有 1 項失敗；醫療請求原與交易共用客服轉介（紅隊 2/6 破防） | pytest 全數 26/26 passed；醫療 `needs_human=False` 直接拒絕，交易 `needs_human=True` 轉客服（紅隊 6/6 PASS） | pytest 失敗數 1→0；**紅隊測試 ASR 33.3%→0.0%**。完整 Eval 集未有修正前歷史總表，故不外推估算。 |

回歸測試：`tests/test_improvement_comparison.py`、`tests/test_mcp_and_retrieval.py`。Qdrant 升級前後數字分開列示；升級後 10 題 Eval 結果由專案作者於 VS Code PowerShell 實測回報。驗證紀錄請參閱 `docs/evidence/validation.md` 與 `reports/redteam.md`。
