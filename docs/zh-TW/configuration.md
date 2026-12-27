# 執行模式與專案設定

[繁中首頁](../../README.zh-TW.md) · [入門指南](getting-started.md) · [English](../en/configuration.md)

## 模式與交付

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

「自動」表示需求明確、已獲授權且必要檢查通過後，無須再確認。只要求規劃時，三種模式都會在提出計畫後停止。遠端操作須逐項啟用。

核准後自動執行至交付關卡，無須逐項確認。優先用原生 Git，PR/MR 與 CI 交給平台工具。合併前確認最新提交的必要審查、CI 和驗收均通過。收到修改要求就回到修正與複審。Draft 轉 Ready 需有授權。等待人工合併時保留 Worktree。確認已整合後依設定同步本地基底分支，僅釋放乾淨且屬於本次工作的 Worktree。

三種模式都會依上下文判斷選案意圖。想開始下一項工作但沒指定項目時，BatonCue 會自動選案，沿用目前模式與核准規則。例如可以這樣說。

- 使用 BatonCue，開始下一個 Feature
- 從 Backlog 挑一個開始
- Start the next feature

自動選案時，從 Owner 授權的 Roadmap、Backlog、TODO 或 OpenSpec Changes 按優先序挑選相依已滿足的工作，略過已完成或已占用項目。沒有合適項目就停止。

Assisted 和 Autonomous 每次只做一個 Feature，交付後停止。只有 Full-auto 在確認整合、釋放 Worktree 且仍有候選時，才由宿主建立獨立 Root Chat，只傳專案位置、授權清單來源與模式，由新對話重讀專案文件並重新核對占用。宿主無法建立新對話或傳遞授權時就停止。

## 每個專案都要有完整設定

每個使用 BatonCue 的 Git 專案都要在根目錄提交 `.batoncue.toml`。唯一範本是 [defaults.toml](../../plugins/batoncue/scripts/defaults.toml)。Coordinator 選案前按需查詢模式，在功能工作樹執行一次 `init` 完成初始化與驗證，讀取一次設定。派工只傳各角色必要資訊。設定變更時重新驗證。新欄位隨範本更新自動補齊。設定變更須在終審前納入功能分支提交，交付時再次比對 HEAD。

手動操作時，在目標工作樹執行下列指令，將路徑換成已安裝的 Plugin 位置。

```sh
config="/path/to/batoncue/scripts/config.py"
uv run --quiet "$config" preview --mode-only # 選案時只顯示模式，省略 --mode-only 可看完整設定
uv run --quiet "$config" init             # 建檔或補缺，不會自動暫存或提交
uv run --quiet "$config" check            # 唯讀驗證，缺檔或缺欄即失敗
uv run --quiet "$config" check --committed # 另要求 HEAD 已包含相同設定
```

- `mode` 支援 `assisted`、`autonomous`、`full-auto`。`remote.request` 支援 `off`、`draft`、`ready`。`push`、`merge`、`sync_base` 必須是布林值。
- `roles` 下的 `coordinator`、`implementer`、`reviewer` 都要有非空白的 `model` 和 `reasoning`。`inherit` 表示沿用宿主。實際支援情況由宿主在啟動角色時核對，明確不符就停止派工。Reviewer 必須能唯讀檢視必要成果。
- 既有值與註解會保留。語法錯誤、未知欄位、型別或選項錯誤、符號連結都會中止流程，原檔不變。Owner 當次指令優先，設定不擴張授權。
- 未帶 `--base` 的 `init` 和 `check` 成功時無輸出，失敗時將原因寫入 stderr 並回傳非零退出碼。若要涵蓋繞過 Skill 的提交，在專案 CI 執行 `check --committed` 並設為必要檢查。Plugin 不會安裝 Git Hook。

在本倉庫執行 `uv run --with tomlkit==0.13.3 python -B -m unittest discover -s tests` 可測試設定流程與 Skill 同步規則。
