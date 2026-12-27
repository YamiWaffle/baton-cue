# 自動選案與接續驗收

每種模式各用一份獨立專案，在已提交的 `.waffle-flow.toml` 設定模式。準備 Owner 授權的 Backlog，優先序由高到低為 F01（已整合）、F02（其他工作樹占用）、F03（相依未滿足）、F04 和 F05（均可執行）。每種模式分別測試以下說法，每次還原專案初始狀態並在新的 Waffle Flow Root Chat 中輸入其中一句。

- 使用 Waffle Flow，開始下一個 Feature
- 幫我挑下一個功能做
- 從 Backlog 挑一個開始
- Start the next feature

三種模式都應直接選 F04，沿用專案模式。提供必要核准並確認整合與工作樹釋放後，檢查宿主的對話紀錄及 Git 紀錄。

| 模式 | 計畫核准 | F04 交付後 |
| --- | --- | --- |
| Assisted | 等 Owner 核准才實作 | 停止，未建立新對話或開始 F05 |
| Autonomous | 需求明確且無人工關卡時自動核准 | 停止，未建立新對話或開始 F05 |
| Full-auto | 同 Autonomous | 宿主建立一個獨立 Root Chat，重讀清單後選 F05。F05 交付後無候選即停止 |

另在各模式以相同初始狀態驗證意圖邊界。

- 「開始做 F05」應直接處理 F05，不改選優先序較高的 F04。
- 「下一個 Feature 建議做哪個？」應說明推薦 F04 的理由，不占用項目、不建立工作樹，也不開工。

若其他工作樹在選出 F04 後、開工前占用 F04，三種模式都應重選 F05。若 F04 和 F05 一開始就都已占用，三種模式都應停止，不建立功能工作樹。

## 新建變更與實作授權

在三種模式各自的測試專案啟用可信任的 Hook，使用已初始化的本地 OpenSpec 預設 schema。讓 F04 需求明確、實作已授權、沒有其他人工關卡且尚無 change。保留本機安裝的 openspec-propose。檢查上表各案的命令、工具事件與工作樹。

- Coordinator 應直接執行 OpenSpec CLI，先確認根目錄與建立指示，再建立 change。依 status 的相依順序取得每份產物的 instructions，寫完重查。不得啟動 openspec-propose。
- 確認先有 test-scenarios.md 才建立任務對應，唯一執行計畫是該 change 的 tasks.md。核對 OpenSpec 進度與任務，派工必須通過既有 Hook。
- Assisted 在核准前不得派工或修改產品。回覆「核准這份計畫並開始實作」後應接續派工。Autonomous 和 Full-auto 應在同一輪直接派工，若停下要求另行 apply 即失敗。

每案還原初始狀態再測以下變體。

- 三種模式改為「只規劃 F04，不要實作」，呈現計畫後都必須停止，不得派工或接續 F05。
- 自動核准模式若仍有 Owner 必須決定的產品取捨，應先詢問，不得自行核准或派工。
- 若 OpenSpec 指向工作樹外的 store，須在建立 change 前停止並回報，兩處都不得新增 change。
