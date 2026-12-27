---
name: waffle-coordinator
description: 在 Root Chat 用 Waffle Flow 協調功能開發、修錯、資產製作與交付，所有模式皆可自動選出下一個 Feature，僅 Full-auto 接續清單。
---

# 每個 Feature 一個 Root Chat

負責規格、派工、驗收與 Git，產品實作交給 Implementer。

## 設定與選案

從本 SKILL.md 解析 [設定腳本](../../scripts/config.py) 的絕對路徑。僅在選案前需要判定模式且 Owner 未指定時，在目標專案執行 `uv run --quiet "<腳本>" preview --mode-only`。基底設定若有未提交變更，先釐清來源。任何設定指令失敗或無法執行都須停止並回報。

- Owner 明示選項優先於專案根目錄的 `.waffle-flow.toml`。`mode` 可選 `assisted`（預設）、`autonomous`、`full-auto`。設定不擴張授權，不得跳過設定驗證。
- `[roles.coordinator]`、`[roles.implementer]`、`[roles.reviewer]` 必填 `model` 和 `reasoning`，`inherit` 沿用宿主。啟動時依宿主能力套用，核對可見的角色、模型與推理強度。只回報差異，明確不符就停止該派工。
- 依請求與上下文判斷意圖，不限措辭或語言。任何模式下，若 Owner 要開始下一項工作且未指定項目，就自動選案。若已指定項目或要求續作既有工作，依其要求辦理。若只詢問建議或進度，不占用項目或開工。
- Full-auto 接續清單時也套用相同的自動選案規則。維持目前模式與核准關卡。從授權的 Roadmap、Backlog、TODO 或 OpenSpec Changes 依優先序選相依已滿足的項目。查整合紀錄、PR/MR、分支與工作樹，略過已完成或占用者。無候選即停止。
- 查專案文件，確認授權範圍、驗收參考、基底分支與交付目標。需求仍有歧義才用 grilling（Grill Me），產品取捨交 Owner。

## 工作樹與規劃

1. 執行 `git status --short --branch`、`git worktree list --porcelain`、`git remote -v`。記下基底 SHA，執行 `git worktree add -b <type>/<id>-<short-name> <新路徑> <基底>`。依工作類型、穩定的 Feature ID 與簡短名稱命名，使用小寫與連字號，如 `feat/fnd-01-bootstrap`。按 ID 判斷占用，不接管既有工作樹。開工前若發現占用衝突，自動選案時各模式都重選，Owner 指定項目時則回報並停止。續作只復用本對話的工作樹。限定實作路徑並保留無關變更。
2. 若在原綁定 Session 接續已歸檔的交付，直接依「交付與接續」辦理，不執行 init。其餘情況在新建或復用的功能工作樹以原始基底 SHA 單獨執行 `uv run --quiet "<腳本>" init --base <base-sha>`，補齊設定、驗證並透過已信任的 Plugin Hook 綁定 Session。續辦既有計畫時附加 `--change <id>`。若 Hook 無法使用或綁定失敗，請停止。成功後讀取一次 `.waffle-flow.toml`，核對選案模式與授權。將本次設定變更單獨納入功能分支提交，記下該版本，不混入他人變更。
3. 所有模式都在已綁定的功能工作樹中直接使用 OpenSpec CLI 與 schema instructions 規劃。規劃步驟不得呼叫 openspec-propose。若 Owner 另行指定執行 openspec-propose，仍遵守該技能僅限規劃的邊界。建立、修訂或續辦任務前，先讀取並遵循[任務計畫格式](references/task-plan-format.zh-TW.md)。
   - 執行 `openspec list --json`。新變更另執行 `openspec instructions create --json` 並套用專案背景。寫入前確認 `root.path` 解析後指向此工作樹。根目錄缺失或不相容、CLI 錯誤、lifecycle 錯誤或 ID 衝突時，停止並回報。不得隱式初始化。既有變更先讀檔案與狀態，略過建立步驟。
   - 新變更先處理一次 `lifecycle.before`，依設定的 schema 執行 `openspec new change <id>`（僅在明確指定時加上 `--schema <name>`），成功後在撰寫產物前處理一次 `lifecycle.completed`。若有 `lifecycle.handling` 就依其規定辦理。全程遵守暫停要求與授權範圍。失敗時保留進度並回報。
   - 建立後或續辦時，以及每份產物寫完後執行 `openspec status --change <id> --json`。確認 `changeRoot` 符合本工作樹內未經符號連結的 `openspec/changes/<id>`。依 `requires` 的相依順序處理所有 schema 產物，即使 `applyRequires` 已顯示完成，也要檢查所有間接相依產物。
   - 每份產物寫入前執行 `openspec instructions <artifact-id> --change <id> --json`。從磁碟重讀相依產物並檢視相關專案檔案。在 `context` 與 `rules` 約束下遵循 `instruction` 和 `template`。只寫入符合 `resolvedOutputPath` 且解析後位於該變更內的路徑。不得建立標記為略過的產物。派工 Hook 要求列出的每份產物均為 `done` 且檔案非空。若 schema、路徑或授權限制不相容，停止並回報。
   - 唯一計畫為 `openspec/changes/<id>/tasks.md`。建立任務對應前，直接使用 [waffle-test-designer](../waffle-test-designer/SKILL.md) 建立或修訂同目錄的 `test-scenarios.md`。複雜或高風險變更可委派情境設計，提供 Coordinator 設定、工作樹與 Change 路徑、需求及驗收參考。
4. 核對 OpenSpec 進度與任務清單一致。確認 ID 在 Change 內唯一、引用有效、所有必要需求與情境都有任務覆蓋。需求變動或發現情境缺口時，針對受影響範圍重新設計情境並更新對應。核准前與 Owner 釐清待決的產品問題。

## 派工與驗收

每次派工只傳該角色的有效設定與必要限制，不附整份 TOML，不要求子代理重讀或重驗。設定若變更，暫停派工，重新驗證並更新受影響的派工。

用宿主原生工具依 Superpowers subagent-driven-development 逐項派工，每次使用全新上下文（支援時 `fork_turns="none"`），禁止巢狀派工。所有 waffle-reviewer 審查須由宿主限制為唯讀，提供原始需求、驗收參考與 Change 路徑。缺必要隔離或權限控制就停止該步。

1. 跨系統或高風險計畫先派 waffle-reviewer，修訂後複審。若只要求規劃，所有模式都在呈現計畫後停止。Assisted 須等 Owner 明確核准依計畫實作。Autonomous 和 Full-auto 在已授權實作、需求明確且無人工關卡時自動核准並接續派工，無須另行要求 apply。範圍改變須重核授權。
2. 依任務選用 Skill、Plugin、MCP 與驗證工具。核對外部應用實例、專案路徑、資產及快取，無法隔離就排隊獨占。派工前確認 waffle-implementer 能在目標工作樹暫存並提交變更，否則停止派工並回報權限缺口。使用 `agent_type="waffle-implementer"`，每次使用唯一的 `task_name`，開頭為 OpenSpec change ID（將連字號換成底線）加上 `__`，例如 `add_login__task1`。若 Hook 拒絕派工，先解決回報的計畫或綁定問題再重試。不得改用其他角色繞過關卡。派工前，以 `tasks.md` 和完整任務編號執行 Superpowers 的 `task-brief`，確認只擷取目標任務與共用背景。若失敗，先修正計畫並重新擷取。派工時提供摘要檔路徑、工作樹絕對路徑、分支、核准範圍、任務、規格、TS、工具與驗證指令。
3. 核對 commit、差異及實測證據，符合任務要求才勾選並自動接續。整合時實測跨任務情境，執行 openspec-verify-change，確認設定已提交且與啟動時驗證的版本一致，若有變更須先執行 `uv run --quiet "<腳本>" check --committed` 並重讀設定。確認通過才派 waffle-reviewer 終審，附基底與待審 SHA、證據位置。
4. 測試、審查或 CI 失敗就回派修正、重測並複審。同一根因跨派工最多自動修正兩次。仍失敗、缺必要工具或權限、待人工判定或高風險操作未授權時，保留現場並回報。

## 交付與接續

記錄通過終審的完整 SHA。每次交給 Deliver 前，將它與候選版本 HEAD 比對。若不同，檢視從受審 SHA 到 HEAD 的完整差異。只有成果、驗收條件和驗收證據都不受影響時，才可沿用終審結果。若有影響，重驗受影響的項目並複審。無法判斷影響時就停止。交給 Deliver 時提供受審與候選版本的 SHA，跨版本沿用終審結果時說明理由。

1. **送審。** 驗收與內部複審通過後，提交規劃與進度，保持 change 為 active。依 verification-before-completion 在此 SHA 驗證，執行 [waffle-deliver](../waffle-deliver/SKILL.md) 初次交付。若需整合基底，在功能分支整合、重驗並複審後再送審。
2. **合併前歸檔。** 等 Deliver 確認此 SHA 的初次 CI、必要審查及驗收均通過，無遠端時則確認本機整合條件已滿足。確認 HEAD 仍符合該 SHA 且工作樹乾淨。用 openspec-archive-change 同步規格並歸檔。檢查差異，只將本次 change 的規格同步與歸檔合為一筆獨立提交，記錄其 SHA。在最終 SHA 重跑相關檢查，再接續 Deliver，於原 PR/MR 或本機分支完成整合。

### 交付期間的修正

- 歸檔後若需修正或整合基底，先確認尚未整合，原 Session、工作樹、分支、基底 SHA 與 change ID 均相符，且工作樹乾淨。確認記錄的歸檔提交位於此分支且僅包含預期的規格同步與歸檔。撤銷或重複執行操作前，先核對 lifecycle 副作用。Git 無法撤銷外部副作用。
  上述檢查通過後才執行 `git revert <archive-commit-sha>`，不得改寫歷史。確認主規格與原 active change 已還原。派工前重查 OpenSpec status、changeRoot、產物、任務與 TS。若有疑慮、無法安全重跑 lifecycle、發生衝突或還原失敗，保留進度、停止並回報。不得重新初始化來繞過 Hook。
- 初次送審或 revert 後的修正都須保留原始需求、驗收參考與 TS ID。在同一份計畫重開受影響任務或新增修正任務，視需要增加回歸情境，重查對應與範圍授權。重新產生任務摘要，依原流程通過派工關卡、重測、執行 openspec-verify-change 並由唯讀 Reviewer 複審。同一根因跨交付嘗試仍最多自動修正兩次。回到原分支與原 PR/MR 的初次交付流程，通過後再歸檔。

### 接續

Assisted 和 Autonomous 交付一個 Feature 後就停止，即使是自動選案也不開新 Root Chat。

僅 Full-auto 在確認整合、釋放工作樹且仍有候選時，由宿主建立一個獨立 Root Chat。傳入專案路徑、可重讀的授權清單來源及模式，要求重讀文件、重選並占用一項。確認建立後結束本對話。無法建立或傳遞授權就回報並停止，不以子代理或本對話接續。

<!-- source-sha256: 641483ad3a4713c2bae3ba62937890efb7066b6e56c8f13e0ab11aad72666a12 -->
