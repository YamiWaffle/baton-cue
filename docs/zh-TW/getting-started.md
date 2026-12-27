# BatonCue 入門指南

適用於 Codex Plugin 0.6.2。第一次建議用 **Assisted**，先看計畫，核准後再讓 Codex 實作。每個功能開一個新對話，後續核准與修正都在原對話進行。

[English](../en/getting-started.md) · [開啟互動教學](getting-started.html) · [查看完整設定](configuration.md)

## 1. 確認安裝

在終端機查詢目前的來源與安裝狀態。

```sh
codex plugin marketplace list
codex plugin list -m batoncue-local --json
```

如果來源是目前的 BatonCue 倉庫，且 `installed` 清單內的 `batoncue` 版本為 `0.6.2`、`enabled` 為 `true`，確認下方 Hook 信任設定後前往第 2 步。

- **首次安裝**　進入 BatonCue 倉庫根目錄，執行下方兩行。
- **來源已正確**　若只缺 Plugin，僅執行第二行。
- **從舊版遷移**　先停用舊外掛，避免兩組 Hook 同時執行。若目標專案已有舊版設定檔，請保留內容並改名為 `.batoncue.toml`，若新檔已存在請手動合併。若 `batoncue-local` 指向其他目錄，先確認不再使用該來源，再執行 `codex plugin marketplace remove batoncue-local`。最後在新版倉庫根目錄執行下方兩行。

```sh
codex plugin marketplace add "$PWD"
codex plugin add batoncue@batoncue-local
```

重跑查詢確認版本與啟用狀態。安裝或更新後，請在 Codex CLI 的 /hooks 或桌面版 Settings → Hooks 審閱並信任 BatonCue 的兩個 Hook。確認可執行 python3、Git、uv 和 OpenSpec CLI（已測試 2.4.2），再於目標專案開新對話。

## 2. 準備目標專案

切換到你的遊戲或應用程式專案。確認 Git 已有基底提交、可用的 uv 和 OpenSpec。

```sh
git rev-parse --verify HEAD
git remote -v
uv --version
openspec --version
```

第一行應印出提交 SHA。若尚無提交，先建立初始提交。第二行沒輸出表示沒有遠端，交付時走本機合併。若專案尚未初始化 OpenSpec，執行以下指令，檢查並提交初始化產生的專案檔案。

```sh
openspec init --tools codex
```

確認 Codex 可使用 Superpowers 與獨立實作代理。若宿主能單獨強制並確認 Reviewer 的唯讀權限，Coordinator 會優先使用原生子代理。

若子代理會繼承寫入權限，Coordinator 會透過 `reviewer.py` 啟動獨立的 Codex CLI 唯讀審查。請先登入 Codex CLI，確認網路連線正常、模型額度足夠，且 CLI 有權儲存工作階段。宿主可能會要求核准啟動。

Coordinator 會在功能工作樹補齊並驗證 `.batoncue.toml`，將設定變更單獨提交。首次執行 uv 可能需要連線取得 Python 3.11 以上版本及 tomlkit。

## 3. 選模式，貼上開場提示

三種模式都適用相同的規劃審查（Planning Review）規則。凡新增或改變產品或工具行為（含修錯）、跨系統或高風險的計畫，都須先通過唯讀 Reviewer 的規劃審查，才能核准或派工。計畫有實質修訂，或續辦時缺少目前版本的通過紀錄，都須重新審查。

| 流程步驟 | Assisted（預設） | Autonomous | Full-auto |
| --- | --- | --- | --- |
| 要求開始下一項，未指定項目 | 自動選案 | 自動選案 | 自動選案 |
| 擬定計畫、執行必要的規劃審查 | 自動 | 自動 | 自動 |
| 核准計畫並開始實作 | **等你核准** | 自動 | 自動 |
| 逐項實作、測試與審查 | 自動 | 自動 | 自動 |
| 任務或成果指定由人驗收 | **等人工驗收** | **等人工驗收** | **等人工驗收** |
| 整體終審、交付檢查與歸檔 | 自動 | 自動 | 自動 |
| 無遠端時合併到本機 | **等你確認** | 自動 | 自動 |
| 有遠端時推送、建立 PR/MR、合併 | **等你分別確認** | 依設定自動執行 | 依設定自動執行 |
| 交付後接續下一項 | 停止 | 停止 | 自動另開新對話 |

「自動」表示需求明確、已獲授權且必要檢查通過後，無須再確認。只要求規劃時，三種模式都會在提出計畫後停止。遠端操作須逐項啟用。Full-auto 須確認整合完成、已釋放工作樹、仍有符合條件的項目，且宿主能另開對話並傳遞授權，才會接續。

### Assisted · 第一次試用

> 使用 BatonCue，以 Assisted 模式開發貓咪移動功能。按住 WASD 時沿對應方向移動並播放走路動畫，放開後停止並回到待機。請先列出計畫與驗收情境，等我核准。

對照 `openspec/changes/<id>/tasks.md` 與 `test-scenarios.md`，檢查以下三點。

- **垂直切分。** 每個行為任務都要能獨立驗收。例如第一項就能測試按住 W 時貓咪持續前進並播放走路動畫，放開後停止並回到待機。把輸入、移動、動畫切換與測試放在同一項，即使取消後續任務也能驗收。
- **任務與情境。** 頂部 Task Groups 目錄按功能分組，每項任務只列一次。Tasks 區段的每個 Task 標題下只有一個同編號核取方塊，下一行縮排寫 `- Tests:` 並引用有效的 TS 編號。步驟用一般編號，避免重複計入進度。
- **任務聲明。** Hook 要求在 Tests 後的下一個非空行寫一項聲明，不縮排，內容與標籤同一行。行為任務用 `**Outcome:**` 寫出使用者操作與可觀察的結果。只有不改變行為的獨立工作可用 `**Exception:**` 說明為何無法納入功能切片，並在 Verification 列出獨立驗收方法。

若要調整，直接在原對話說明。確認目前計畫已通過規劃審查且符合需求後，回覆

> 核准計畫，開始實作。

### Autonomous · 單一修正

> 使用 BatonCue，以 Autonomous 模式修復貓咪碰撞穿牆問題。請先重現問題並加入回歸測試，完成實作、測試與審查後，依專案設定和授權交付。

### Full-auto · 接續清單

> 使用 BatonCue，以 Full-auto 模式依 ROADMAP.md 的優先順序，逐項完成所有符合條件的工作。只授權清單內的項目，遇到需要人工決策的項目請停下回報。

請先確認清單存在、範圍清楚且相依關係可判斷。若宿主無法另開對話，流程會停止。明示模式優先於專案設定，切換模式不會擴張授權。

## 4. 驗收與交付

1. **看實作證據。** Coordinator 管理功能分支和工作樹，逐項交給 Implementer 測試、實作與提交。派工前須確認暫存與提交權限。只有核准的任務明定不變更版本庫且免提交時，才可略過這兩項權限檢查，並須記錄驗證前後的完整 HEAD SHA 與工作樹狀態。
2. **看整體結果。** Reviewer 以唯讀方式審查。貓咪範例要看 Play Mode 操作或錄影，確認移動方向和動畫切換。若仍缺人工驗收，補足證據再交付。
3. **確認交付目標。** 驗收與終審通過後，Coordinator 提交規劃與進度，讓變更維持進行中，先由 Deliver 執行初次檢查。通過後才同步規格並歸檔，將規格同步與歸檔合為一筆獨立提交。在最終版本重跑相關檢查後，再由 Deliver 完成整合。沒有遠端時可在 Assisted 中回覆「同意將此功能分支合併到本機 main」，請換成實際基底分支。有遠端時，預設 `push = false`、`request = "off"`、`merge = false`，需要遠端交付時先確認設定、授權與平台工具。整合確認後才清理工作樹。

### 卡住時怎麼辦？

- **找不到 Skill**　重查來源與版本，確認在安裝後新開的目標專案對話中使用。
- **無法提交**　請宿主確認 Implementer 能寫入該工作樹的 Git 索引、物件及功能分支紀錄。修正後在原對話說「請重新檢查派工權限，沿用原工作樹繼續」。
- **缺少驗收證據**　請 Coordinator 列出未通過的 TS、缺少的證據和待決事項，再逐項補齊。

### CLI 沙箱無法寫入 uv 快取

若看到快取鎖權限錯誤，可在目標專案的終端機設定本次工作階段專用的快取，先下載依賴再啟動 Codex。以下路徑適用於使用預設 Codex 目錄的 macOS 與 Linux。

```sh
export UV_CACHE_DIR="$(mktemp -d)"
uv run --quiet "$HOME/.codex/plugins/cache/batoncue-local/batoncue/0.6.2/scripts/config.py" preview --mode-only
codex
```

預覽只讀取模式，不會建立專案設定。請確認預覽成功再開啟 Codex。桌面版若未繼承終端機環境，請在宿主中允許存取所需快取。
