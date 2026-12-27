# 任務計畫格式

唯一可執行計畫為 `openspec/changes/<id>/tasks.md`。依專案 OpenSpec schema，將 Superpowers writing-plans 的內容整合到此檔，不另建計畫。若 schema 與下列規則衝突，派工前先回報。

## 結構

- 在第一個任務前寫明目標、規格與情境路徑、作法、工具及全域限制，共用決策也寫在此處。個別任務所需的背景寫在該任務內。
- 共用背景之後，即使只有一組，也要依序寫 `## Task Groups`、三欄 Markdown 表格和 `## Tasks`。表頭可翻譯，依序為群組編號、名稱、任務編號。每組一列，兩端保留直線，分隔列每欄至少三個連字號。每個任務編號恰列一次，多項用 `、`、`,` 或 `，` 分隔。目錄只供導覽，不放核取方塊或執行指令。
- `## Tasks` 下直接列任務，勿穿插群組或其他一至三級標題。Superpowers 會把目錄帶入每份摘要，只有指定任務可執行。
- 每個任務使用一個不縮排的 `### Task 1.1: 標題`。任何語言都保留英文 `Task`。使用唯一且穩定的數字編號，可用點分隔。首段須符合所屬群組編號。所有任務標題層級一致，只有實際派工項目能用 Task 標題。
- 下一個非空行寫一個不縮排、同編號的 `- [ ] 1.1 說明`。緊接著縮排寫一行 `- Tests: TS-001, TS-002`，引用同目錄 `test-scenarios.md` 的有效編號，所有情境都要有任務覆蓋。步驟用一般編號。OpenSpec 連巢狀清單與程式碼區塊內的核取方塊都會計數，請勿額外加入。
- 續辦舊計畫時原地將舊群組標題移入目錄並補齊任務標題，保留既有編號、完成狀態與情境對應。核准前解決重複編號、缺少對應等問題。只有 Coordinator 能將已驗收項目勾為 `[x]`。

## 強制垂直切分

依使用者功能或流程分組。從最小完整成功路徑開始，再按替代操作、失敗或邊界情境拆分。每項行為任務最遲須在任務審查時交付至少一個可觀察的情境。相關 TS 可共用任務。必要的邏輯、資料、資產、畫面、串接與測試都放入該任務的 Steps。禁止按技術層、檔案、元件或階段分組或派工。可依賴先前已驗收的功能。只有額外的跨任務檢查可留到最終審查。

在 Tests 後的下一個非空行寫且只寫一項聲明，不縮排，保留英文標籤並在同一行填寫非空內容。Hook 檢查語法，規劃審查判斷語意。

- `**Outcome:**` 寫出使用者操作與可觀察結果。即使取消所有後續任務，Verification 仍須能驗證此結果。例如購買失敗時，一併處理拒絕交易、顯示原因與保留餘額。
- `**Exception:**` 僅限不改變行為的獨立工作，例如純重構、遷移、基礎建設、調查、獨立資產或驗證。說明為何無法納入功能切片，並在 Verification 寫出獨立驗收方法。功能所需的前置技術層不符合例外資格。

每次交付都須維持既有業務規則，例外任務也適用。依規格和既有行為找出受影響的規則。共用規則寫入 Global Constraints，每項受影響的任務引用適用的 TS。Steps 說明如何維持規則，Verification 列出具體反例、預期結果及任務審查時要核對的狀態。既有檢查足夠時可沿用。只有在規則仍成立時才可拆分或調整順序。規則不明或衝突時須在核准前提請釐清。

例如，若購買不得透支，第一個開放購買的任務就必須拒絕餘額 49 購買價格 50 的道具，餘額與背包均維持不變。即使按鈕已停用，也要透過購買操作驗證。後續任務可改善提示，並須重跑這項檢查。

續辦時為每項任務補上聲明，已驗收工作記錄實際結果。保留歷史紀錄。未完成的水平任務須重新規劃為完整切片，核准前核對編號與 TS 對應。

## 內容與驗證

每項任務以粗體標籤列出 **Files**（新增、修改及測試的確切路徑）、**Interfaces**（輸入、輸出、簽章、相依關係，沒有則明示）、**Steps** 和 **Verification**。寫明具體數值、測試案例、指令與預期結果、證據位置及提交範圍。Hook 檢查結構與 TS 對應，Reviewer 判斷可行性與語意覆蓋。區分任務審查應提供的證據與最終審查應完成的整合檢查。每項後續檢查須指明負責任務或階段及方法。

預設須提交。驗證或調查若不變更版本庫，可寫 **Files:** 無。不變更版本庫。在 **Verification** 明定免提交、須記錄完整受驗 SHA、前後狀態檢查及各 TS 證據（內文或可存取的位置）。納入版本控制的報告或腳本仍須提交。

簡單任務每欄可只寫一行。按需用 **Depends On** 列出前置任務完整編號及所需成果，派工前確認相依無循環且前置成果已驗收。用 **Preconditions** 說明環境與資料條件，**Acceptance** 記錄人工驗收者及判準。這些條件由 Coordinator 與 Reviewer 核對。

- 遷移或破壞性操作以 **Rollback** 說明復原觸發條件、步驟與資料完整性檢查。若不可逆，明示限制並先確認授權。
- 效能任務以 **Baseline** 記錄初值、量測環境、方法與目標，同條件複測。
- 探索任務寫明問題、範圍、停止條件及可檢視的產出。混合任務逐項驗證。
- 純重構前後執行行為保護測試。一次性腳本與實驗須驗證輸入、輸出及副作用。修錯先用回歸測試重現。

產品或可重複使用的工具新增或變更行為時，列出失敗測試及原因、最小實作、測試轉綠、重構與重跑測試套件。資產等非程式任務列出參考、檢視環境、操作、可觀察判準及證據。標明必要的人工驗收。

在功能工作樹執行 `openspec instructions apply --change <id> --json`，對照核取方塊核對任務說明、總數與完成狀態。Superpowers 依完整任務標題編號擷取摘要，CLI 清單序號可能不同。Coordinator 的摘要操作見[派工程序](delegation.zh-TW.md)。

## 三個可觀察行為的範例

```md
# 標題畫面
**Goal:** 啟動時顯示 Sunrise，可預覽 Sunset 並在兩者間切換。
**Spec:** specs/title/spec.md 與 test-scenarios.md
**Approach:** 使用既有的繪圖程式與 assets/sun.png。
**Global Constraints:** Python 3，已核准的 1280×720 版面。

## Task Groups

| 群組 | 名稱 | 任務 |
|---|---|---|
| 1 | 開啟卡片 | 1.1, 1.10 |
| 2 | 切換畫面 | 2.1 |

## Tasks

### Task 1.1: 啟動程式顯示 Sunrise

- [ ] 1.1 啟動程式顯示 Sunrise
  - Tests: TS-001
**Outcome:** 啟動程式，卡片在太陽上方顯示 Sunrise。
**Files:** 修改 launch.py 並新增 tests/test_launch.py。
**Interfaces:** open_card() 使用既有繪圖程式顯示 Sunrise。
**Steps:**
1. 測試「啟動程式」會顯示 Sunrise。執行 python3 -m pytest tests/test_launch.py，預期因缺少 open_card() 而失敗。
2. 啟動時呼叫 open_card()。重跑至通過，重構並在驗證後只提交上述檔案。

**Verification:** 執行 python3 -m pytest，預期全部通過。執行 python3 launch.py。確認太陽上方顯示 Sunrise 且文字未裁切。任務報告附上測試摘要與截圖，供 Owner 驗收版面。

### Task 1.10: 開啟預覽顯示 Sunset

- [ ] 1.10 開啟預覽顯示 Sunset
  - Tests: TS-002
**Outcome:** 開啟預覽，卡片在太陽上方顯示 Sunset。
**Files:** 修改 preview.py 並新增 tests/test_preview.py。
**Interfaces:** preview_card() 使用既有繪圖程式顯示 Sunset。
**Steps:**
1. 測試「開啟預覽」會顯示 Sunset。執行 python3 -m pytest tests/test_preview.py，預期因缺少 preview_card() 而失敗。
2. 在預覽入口呼叫 preview_card()。重跑至通過，重構並在驗證後只提交上述檔案。

**Verification:** 執行 python3 -m pytest，預期全部通過。執行 python3 preview.py。確認太陽上方顯示 Sunset 且文字未裁切。任務報告附上測試摘要與截圖，供 Owner 驗收版面。

### Task 2.1: 啟動後按兩次空白鍵顯示 Sunset → Sunrise

- [ ] 2.1 啟動後按兩次空白鍵顯示 Sunset → Sunrise
  - Tests: TS-001, TS-002, TS-003
**Outcome:** 啟動後按兩次空白鍵，卡片在太陽上方顯示 Sunset → Sunrise。
**Depends On:** 1.1, 1.10
**Files:** 修改 launch.py 並新增 tests/test_toggle.py。
**Interfaces:** on_space() 使用既有繪圖程式顯示 Sunset → Sunrise。
**Steps:**
1. 測試「啟動後按兩次空白鍵」會顯示 Sunset → Sunrise。執行 python3 -m pytest tests/test_toggle.py，預期因缺少 on_space() 而失敗。
2. 綁定空白鍵至 on_space()，交替呼叫 preview_card() 與 open_card()。重跑至通過，重構並在驗證後只提交上述檔案。

**Verification:** 執行 python3 -m pytest，預期全部通過。執行 python3 launch.py 並按兩次空白鍵。確認太陽上方顯示 Sunset → Sunrise 且文字未裁切。任務報告附上測試摘要與截圖，供 Owner 驗收版面。
```
