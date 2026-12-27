# 任務計畫格式

唯一可執行計畫為 `openspec/changes/<id>/tasks.md`。依專案 OpenSpec schema，將 Superpowers writing-plans 的內容整合到此檔，不另建計畫。若 schema 與下列規則衝突，派工前先回報。

## 結構

- 在第一個任務前寫明目標、規格與情境路徑、作法、工具及全域限制，共用決策也寫在此處。個別任務所需的背景寫在該任務內。
- 共用背景之後，即使只有一組，也要依序寫 `## Task Groups`、三欄 Markdown 表格和 `## Tasks`。表頭可翻譯，依序為群組編號、名稱、任務編號。每組一列，兩端保留直線，分隔列每欄至少三個連字號。每個任務編號恰列一次，多項用 `、`、`,` 或 `，` 分隔。目錄只供導覽，不放核取方塊或執行指令。
- `## Tasks` 下直接列任務，勿穿插群組或其他一至三級標題。Superpowers 會把目錄帶入每份摘要，只有指定任務可執行。
- 每個任務使用一個不縮排的 `### Task 1.1: 標題`。任何語言都保留英文 `Task`。使用唯一且穩定的數字編號，可用點分隔。首段須符合所屬群組編號。所有任務標題層級一致，只有實際派工項目能用 Task 標題。
- 下一個非空行寫一個不縮排、同編號的 `- [ ] 1.1 說明`。緊接著縮排寫一行 `- Tests: TS-001, TS-002`，引用同目錄 `test-scenarios.md` 的有效編號，所有情境都要有任務覆蓋。步驟用一般編號。OpenSpec 連巢狀清單與程式碼區塊內的核取方塊都會計數，請勿額外加入。
- 續辦舊計畫時原地將舊群組標題移入目錄並補齊任務標題，保留既有編號、完成狀態與情境對應。核准前解決重複編號、缺少對應等問題。只有 Coordinator 能將已驗收項目勾為 `[x]`。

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

## 程式與資產任務範例

```md
# 標題畫面
**Goal:** 啟動時顯示 Sunrise。
**Spec:** specs/title/spec.md 與 test-scenarios.md
**Approach:** 讀取 UTF-8 標題並顯示在 PNG 上。
**Global Constraints:** 使用 Python 3 與已核准的 1280×720 版面。

## Task Groups

| 群組 | 名稱 | 任務 |
|---|---|---|
| 1 | 標題與背景 | 1.1、1.10 |
| 2 | 整合 | 2.1 |

## Tasks

### Task 1.1: 讀取標題

- [ ] 1.1 載入標題並去掉結尾換行
  - Tests: TS-001

**Files:** 新增 title.py 與 tests/test_title.py。
**Interfaces:** read_title(path: Path) -> str 提供字串給渲染器。
**Steps:**
1. 對內容為 "Sunrise\n" 的 UTF-8 檔案，斷言 read_title 回傳 "Sunrise"。
2. Run: python3 -m pytest tests/test_title.py
   Expected: FAIL，因為 title.py 尚不存在。
3. 讀取 UTF-8 文字並移除結尾換行。重跑第 2 步，預期 PASS。
4. 按需重構，驗證後只提交上述兩個檔案。

**Verification:** Run: python3 -m pytest
Expected: 全部測試通過。在任務報告附上測試摘要。

### Task 1.10: 製作背景

- [ ] 1.10 匯出日出背景
  - Tests: TS-002

**Files:** 從 art/sunrise.svg 建立 assets/sunrise.png。
**Interfaces:** 啟動畫面以 1280×720 載入 assets/sunrise.png。
**Steps:**
1. 依目標尺寸匯出。執行 python3 preview.py 開啟預覽。
   Expected: 標題畫面開啟。
2. 以 100% 比例對照 art/approved.png。驗證後只提交 PNG。

**Verification:** 確認太陽位於文字下方且字母未被裁切。
在任務報告附上 1280×720 截圖供 Owner 簽核。

### Task 2.1: 整合啟動畫面

- [ ] 2.1 串接標題與背景
  - Tests: TS-001, TS-002

**Depends On:** 1.1, 1.10
**Preconditions:** 預覽工具可用，已有核准版面。
**Files:** 修改 launch.py，新增 tests/test_launch.py。
**Interfaces:** 使用 read_title 與 assets/sunrise.png。
**Steps:**
1. 測試啟動畫面是否載入指定背景並顯示 Sunrise。執行 python3 -m pytest tests/test_launch.py，預期因尚未串接而失敗。
2. 完成串接，重跑至通過，按需重構。驗證後僅提交上述兩個檔案。

**Verification:** 執行 python3 -m pytest，預期全數通過。執行 python3 launch.py，預期日出上方顯示完整 Sunrise。在報告附測試摘要及截圖。
**Acceptance:** Owner 對照核准版面確認文字位置。
```
