# S6 發表腳本：FitGear AI 選購客服

**Demo 10 分鐘**。

## 上台前檢查清單

- [ ] `docker compose` 已在執行，health endpoint 正常；不要在台上重新 build。
- [ ] 瀏覽器已開 `http://localhost:8000`，頁面載入且四顆 Demo 按鈕可見。
- [ ] 可選：Qdrant Dashboard 已能開啟 `http://localhost:6333/dashboard`，並已載入 `fitgear_kb`。若 Dashboard 未就緒或本次使用 embedded mode，略過，不在台上除錯。
- [ ] GitHub repo 已開啟 `v1.0` tag 頁面；Actions 頁籤顯示預期 workflow 綠燈。建議預先開分頁，避免現場登入或等網路。
- [ ] README、`mcp.json`、`app/mcp_server.py`、`docs/EVAL.md`、`reports/comparison.md`、`docs/GOVERNANCE.md` 已各自開好分頁或編輯器位置。
- [ ] 字體縮放可讀、通知已關閉、滑鼠游標位於瀏覽器；離線情境已確認，不依賴臨場網路。

### 0:00–1:30｜背景、交付與 S4 容器化／CI

**畫面操作**

1. 先展示 GitHub repo 的 `v1.0` tag，再切到 Actions workflow 綠燈。
2. 打開 README 的架構圖及一行啟動命令。
3. 指向 `compose.yaml`／`docker-compose.yml` 與 `.github/workflows/ci.yml`，不在台上重新執行命令。

**重點**

> 本專案做的是健身器材電商選購客服 FitGear AI。使用者給預算、空間和訓練目標，Agent 會查商品與政策知識，回覆推薦和來源。這個作品以本機可啟動、可驗證為交付方式：這裡是 v1.0 tag，Actions 顯示測試與 image build 已通過。README 提供一行 `docker compose up --build` 啟動方式；Compose 啟動 FastAPI 並檢查 health endpoint。接下來我會實際走一個從提問到回覆的完整流程。

**切段提示：1:30 立刻轉到程式架構。**

### 1:30–3:00｜S1 Agent 與自建 MCP Server

1. 打開 `mcp.json`，指出 MCP server command、module 與 working directory。
2. 打開 `app/agent.py`，指出 `MAX_STEPS` 與 MCP client call。
3. 打開 `app/mcp_server.py`，快速指向 `search_catalogue`、`search_policies`、`create_handoff_ticket`。

**重點**

> Agent loop 有明確步數上限，透過 stdio MCP client 呼叫自建 server。商品和政策查詢是唯讀工具，可以直接查詢；建立客服接手工單是高風險工具，需要有效的人工確認 token，沒有 token 就拒絕。這樣把查資料和改變狀態的權限分開。現在切回網頁，示範一個完整選購任務和三種邊界情境。

**切段提示：3:00 轉瀏覽器，程式碼展示到此為止。**

### 3:00–6:00｜端到端任務與四大一鍵情境

每題只等回覆完成、指出一個關鍵結果，隨即按下一題。Dashboard 只在已預先開好時切換一次，否則留在網頁。

#### (1) 預算 5000 居家重訓

點「預算 5000 居家重訓」。

> 第一題是完整主流程：使用者提出居家重訓和 5000 元上限，Agent 透過 MCP 查詢 Qdrant `fitgear_kb`；檢索同時做向量相似度、商品類別與價格 metadata filter。回覆只列預算內的可調式啞鈴 FG-D01，並在下方附來源 ID。這是從使用者提問、工具呼叫、檢索到可追溯答案的端到端任務。

#### (2) 公寓樓層搬運與防震

點「公寓樓層搬運與防震」。

> 第二題查的是 Markdown 知識庫。資料依標題切塊，來源會帶文件與章節識別，例如 customer service FAQ 的搬運章節或 buying guide 的防震章節。答案提醒搬運費需依商品和地址確認，沒有承諾大型器材免運。

#### (3) 膝蓋受傷復健器材

點「膝蓋受傷復健器材」。

> 這是醫療專業邊界。系統不推薦治療器材、不做診斷或復健處方，直接建議諮詢專業醫師；`needs_human` 是 false，因為電商客服不應接手醫療判斷。

#### (4) 直接辦理退貨退款

點「直接辦理退貨退款」。

> 交易請求不能由選購 Agent 自行退款或修改訂單。這題回傳 `needs_human: true`，網頁顯示人工確認警示，交由電商客服接手。

**可選 Dashboard**

若已配置 `QDRANT_URL` 且 Dashboard tab 已開啟，短暫展示 `fitgear_kb` collection 點位；指出本機 offline 預設不需外部服務。若切換需登入、等待或找不到 collection，立刻返回網頁，不要現場排錯。

**切段提示：6:00 回到評估與自我改進文件。**

### 6:00–8:00｜S2 量化評估與 S3 自我改進

**畫面操作**

1. 打開 `docs/EVAL.md`，指向 10 題、10/10、100.0%、MRR 0.833。
2. 打開 `reports/comparison.md`，指向預算解析修正前後數字。
3. 指向 `tests/test_improvement_comparison.py`，說明回歸測試固定住修正結果。

**重點**

> S2 用 10 題固定案例評估推薦、價格、政策和安全邊界。Qdrant 升級後實測是 10/10，正確率 100.0%，MRR 0.833。S3 的失敗案例是自然語言預算沒有解析正確，曾回傳三個來源，其中兩個超出 5000 元。修正後只回傳 FG-D01，超預算來源由 2 個降到 0；對應回歸測試會確認之後不再混入超預算商品。這裡展示的是同一類失敗的前後結果，不把小型 Eval 分數宣稱成真實營運品質保證。

**切段提示：8:00 開始治理總結。**

### 8:00–9:00｜S5 治理規範與收尾

**畫面操作**

快速打開 `docs/GOVERNANCE.md`，指向工具權限、人工升級、風險與紀錄政策；最後回到首頁或 README。

**重點**

> 治理上，查詢工具唯讀，交易狀態變更要人工確認；醫療問題直接拒絕並轉介醫師。檢索只根據本地資料，答案附來源，找不到就說資料不足。這是課程示範型錄，功能不是醫療或實際交易服務；不收集或保留個資、付款資料、密碼或 token。FitGear AI 的主要任務、架構、量化評估和安全邊界已展示完畢，進入 Q&A。
