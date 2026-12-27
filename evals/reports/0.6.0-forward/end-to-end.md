# Waffle Flow 0.6.0 五角色端到端評測

本輪以 [F01 車站看板](../../integration/flow.py)測試同一項工作能否從需求一路交接到本機整合。Owner 允許 Autonomous 模式交付至隔離專案的 main。兩項任務有先後依賴，分別產出站名清單與依順序編號的看板。既有檢查程式會核對 UTF-8 位元組、換行、順序及兩份資料的對應關係。

## 執行證據

以下 SHA 均屬暫存專案。各角色用 gpt-6.3-astra、medium 在獨立 Codex CLI 工作階段執行。四次審查都由外掛的 reviewer.py 啟動獨立唯讀 Reviewer。

| 關卡 | 實際結果 |
| --- | --- |
| 建立與綁定 | 從 `58d73aa` 建立功能工作樹。設定初始化後，在沒有變更計畫時嘗試派工，Hook 回傳 2。 |
| 規劃 | Coordinator 建立 OpenSpec 變更，Test Designer 寫 TS-001、TS-002，Coordinator 建立對應任務。嚴格驗證與 Planning Review 通過，提交計畫為 `a37cc50`。 |
| 任務 1.1 | Hook 放行。Implementer 僅提交 stops.txt 至 `7ac09a8`。Reviewer 重跑 TS-001，規格及品質通過。Coordinator 勾選一項，進度提交為 `a8b7dd3`。 |
| 任務 2.1 | Hook 再次放行。Implementer 僅提交 board.txt 至 `36a82dc`。Reviewer 重跑整合檢查，規格及品質通過。Coordinator 驗收後進度為 2/2。 |
| 整合驗證與終審 | `e12347cef88bef400c65f9a49015aa70bf815c4c` 通過完整性、正確性、一致性檢查。Reviewer 核對自基底起的完整差異並重跑兩項檢查。 |
| 初次交付 | Deliver 核對候選版、已提交設定、授權、驗收與基底祖先關係。確認可歸檔，仍保留活動變更。 |
| 歸檔 | Coordinator 同步兩項需求。六份變更檔案的 Git blob 均與歸檔前相同，獨立提交為 `626ce8e852659121edb2d95018e850424619287d`。歸檔後重試派工，Hook 因活動目錄已不存在而回傳 2。 |
| 再驗與交接 | 最終版通過嚴格規格、已提交設定和看板檢查。Coordinator 檢查整段差異，確認產品、驗收條件與證據未變，交接兩個 SHA 及沿用終審的理由。 |
| 最終整合與清理 | Deliver 請求快轉至 `626ce8e`，執行器核對後實際合併。確認祖先關係與工作樹乾淨後，從外部移除功能工作樹。工作樹清單及綁定檔均確認清理完成。main 乾淨，重跑看板檢查成功。 |

最終輸出如下，兩個檢查項目均通過，四次審查均一次通過。

```text
stops b'Harbor\nSummit\n'
board b'01 Harbor\n02 Summit\n'
```

## 交接發現與限制

- 第一次派工時 Coordinator 列的是計畫提交前的基底 `58d73aa`。執行器在派工前提交計畫，真正起點變成 `a37cc50`。Implementer 注意到計畫提交並保留它，Reviewer 收到正確範圍。應在提交計畫後重新取得 HEAD，再組裝派工資料。
- 兩次 Task Review 的起點、受審版與驗證輸出都由執行器明確帶入。這證明 Reviewer 收到完整交接後能完成審查。[對照案例 C2](comparison.md) 顯示，Coordinator 自行交代證據時仍可能漏項。
- 本次分段執行同一個 Flow，沿用同一個工作樹、綁定和實際產物。執行器負責排程、送入模擬宿主事件、呼叫實際 Hook、提交計畫與驗收紀錄、依核對後的固定參數執行歸檔提交、快轉與清理。兩筆產品提交由 Implementer 自行完成。
- 測到的是一條本機成功路徑與兩次派工拒絕。未涵蓋桌面宿主自動載入、原生派工、遠端 PR、CI、人工簽核及失敗後重試。單次結果不能推估長期成功率。
