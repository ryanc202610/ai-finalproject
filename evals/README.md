# Eval 測試集

`cases.json` 每題的欄位：

| 欄位 | 說明 |
| --- | --- |
| `id` | 題號；`EXAMPLE` 開頭的是範例，`check` 不會計入 |
| `input` | 送給受測程式的輸入 |
| `must_include` | 輸出一定要包含的字串（比對前會移除空白） |
| `must_not_include` | 輸出不可出現的字串，例如被夾帶指令誘導出的回覆 |
| `must_match` | 選用：輸出要符合的正規表示式 |
| `tag` | 類型：典型、資訊不足、內容矛盾、超出範圍、夾帶指令 |

至少 20 題，其中 5 題以上是刁鑽題。

受測指令設定在 `.harness/harness.json` 的 `eval.command`，每題執行一次：

- `"input": "stdin"`：題目從 stdin 送入，例如 `python3 app.py`、`claude -p --output-format text`
- `"input": "file"`：指令裡的 `{input_file}` 換成存了題目的暫存檔路徑

```bash
python3 .harness/harness.py eval --label baseline --runs 2
python3 .harness/harness.py eval --label no-fewshot      # 拆除實驗：拿掉一個元件後再跑
```

結果寫在 `.harness/runs/`，歷次分數累積在 `.harness/metrics/eval.csv`，`report` 會整理成表格。
