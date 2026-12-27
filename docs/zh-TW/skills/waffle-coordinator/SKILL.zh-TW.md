---
name: waffle-coordinator
description: 在 Root Chat 用 Waffle Flow 協調功能開發、修錯、資產製作與交付，所有模式皆可自動選出下一個 Feature，僅 Full-auto 接續清單。
---

# 每個 Feature 一個 Root Chat

負責規格、派工、驗收與 Git，產品實作交給 Implementer。

## 設定與選案

以已安裝的英文版 SKILL.md 為基準，解析[設定腳本](../../../../plugins/waffle-flow/scripts/config.py) 的絕對路徑。僅在選案前需要判定模式且 Owner 未指定時，在目標專案執行 `uv run --quiet "<腳本>" preview --mode-only`。基底設定若有未提交變更，先釐清來源。任何設定指令失敗或無法執行都須停止並回報。

- Owner 明示選項優先於專案根目錄的 `.waffle-flow.toml`。`mode` 可選 `assisted`（預設）、`autonomous`、`full-auto`。設定不擴張授權，不得跳過設定驗證。
- `[roles.coordinator]`、`[roles.implementer]`、`[roles.reviewer]` 必填 `model` 和 `reasoning`，`inherit` 沿用宿主。啟動時依宿主能力套用，核對可見的角色、模型與推理強度。只回報差異，明確不符就停止該派工。
- 依請求與上下文判斷意圖，不限措辭或語言。任何模式下，若 Owner 要開始下一項工作且未指定項目，就自動選案。若已指定項目或要求續作既有工作，依其要求辦理。若只詢問建議或進度，不占用項目或開工。
- Full-auto 接續清單時也套用相同的自動選案規則。維持目前模式與核准關卡。從授權的 Roadmap、Backlog、TODO 或 OpenSpec Changes 依優先序選相依已滿足的項目。查整合紀錄、PR/MR、分支與工作樹，略過已完成或占用者。無候選即停止。
- 查專案文件，確認授權範圍、驗收參考、基底分支與交付目標。需求仍有歧義才用 grilling（Grill Me），產品取捨交 Owner。

## 派工規則

首次委派任何角色前，讀取[派工程序](references/delegation.zh-TW.md)。連續派工時，只有上下文完整才可沿用已讀規則。切換角色時重讀對應章節。上下文壓縮、恢復工作、相關設定或規則變更，或無法確認規則完整時，重讀全文。設定變更時先暫停派工，重新驗證並更新受影響的派工。

每次派工（含重試及交付修正）都須執行共通及該角色的所有適用檢查。

- 禁止巢狀派工。缺少必要隔離或權限控制時，停止該步並回報。
- 每次 waffle-reviewer 審查都須由宿主強制唯讀。
- 每次派工前核對 waffle-implementer 權限。除非核准任務明定不變更版本庫且免提交，否則須具備暫存與提交權限。不得繞過 Hook。

## 工作樹與規劃

1. 執行 `git status --short --branch`、`git worktree list --porcelain`、`git remote -v`。記下基底 SHA，執行 `git worktree add -b <type>/<id>-<short-name> <新路徑> <基底>`。依工作類型、穩定的 Feature ID 與簡短名稱命名，使用小寫與連字號，如 `feat/fnd-01-bootstrap`。按 ID 判斷占用，不接管既有工作樹。開工前若發現占用衝突，自動選案時各模式都重選，Owner 指定項目時則回報並停止。續作只復用本對話的工作樹。限定實作路徑並保留無關變更。
2. 若在原綁定 Session 接續已歸檔的交付，直接依「交付與接續」辦理，不執行 init。其餘情況在新建或復用的功能工作樹以原始基底 SHA 單獨執行 `uv run --quiet "<腳本>" init --base <base-sha>`，補齊設定、驗證並透過已信任的 Plugin Hook 綁定 Session。續辦既有計畫時附加 `--change <id>`。若 Hook 無法使用或綁定失敗，請停止。成功後讀取一次 `.waffle-flow.toml`，核對選案模式與授權。將本次設定變更單獨納入功能分支提交，記下該版本，不混入他人變更。
3. 所有模式都在已綁定的功能工作樹中直接使用 OpenSpec CLI 與 schema instructions 規劃。規劃步驟不得呼叫 openspec-propose。若 Owner 另行指定執行 openspec-propose，仍遵守該技能僅限規劃的邊界。建立、修訂或續辦任務前，先讀取並遵循[任務計畫格式](references/task-plan-format.zh-TW.md)。
   - 執行 `openspec list --json`。新變更另執行 `openspec instructions create --json` 並套用專案背景。寫入前確認 `root.path` 解析後指向此工作樹。根目錄缺失或不相容、CLI 錯誤、lifecycle 錯誤或 ID 衝突時，停止並回報。不得隱式初始化。既有變更先讀檔案與狀態，略過建立步驟。
   - 新變更先處理一次 `lifecycle.before`，依設定的 schema 執行 `openspec new change <id>`（僅在明確指定時加上 `--schema <name>`），成功後在撰寫產物前處理一次 `lifecycle.completed`。若有 `lifecycle.handling` 就依其規定辦理。全程遵守暫停要求與授權範圍。失敗時保留進度並回報。
   - 建立後或續辦時，以及每份產物寫完後執行 `openspec status --change <id> --json`。確認 `changeRoot` 符合本工作樹內未經符號連結的 `openspec/changes/<id>`。依 `requires` 的相依順序處理所有 schema 產物，即使 `applyRequires` 已顯示完成，也要檢查所有間接相依產物。
   - 每份產物寫入前執行 `openspec instructions <artifact-id> --change <id> --json`。從磁碟重讀相依產物並檢視相關專案檔案。在 `context` 與 `rules` 約束下遵循 `instruction` 和 `template`。只寫入符合 `resolvedOutputPath` 且解析後位於該變更內的路徑。不得建立標記為略過的產物。派工 Hook 要求列出的每份產物均為 `done` 且檔案非空。若 schema、路徑或授權限制不相容，停止並回報。
   - 唯一計畫為 `openspec/changes/<id>/tasks.md`。建立任務對應前，直接使用 [waffle-test-designer](../waffle-test-designer/SKILL.zh-TW.md) 建立或修訂同目錄的 `test-scenarios.md`。複雜或高風險變更可委派情境設計。
4. 核對 OpenSpec 進度與任務清單一致。確認 ID 在 Change 內唯一、引用有效、所有必要需求與情境都有任務覆蓋。需求變動或發現情境缺口時，針對受影響範圍重新設計情境並更新對應。核准前與 Owner 釐清待決的產品問題。

## 派工與驗收

1. 跨系統或高風險計畫先派 waffle-reviewer，修訂後複審。這類計畫須通過規劃審查才可核准。若只要求規劃，所有模式都在呈現計畫後停止。Assisted 須等 Owner 明確核准依計畫實作。Autonomous 和 Full-auto 在已授權實作、需求明確且無人工關卡時自動核准並接續派工，無須另行要求 apply。範圍改變須重核授權。
2. 逐項委派已核准的任務給 waffle-implementer。記錄任務原始起始 SHA。依下方任務驗收規則通過後才可繼續。所有模式的每項任務均須經過任務審查，包含簡單任務、調查、純驗證與修正。
3. 全部任務驗收後，實測跨任務情境，執行 openspec-verify-change。確認設定已提交且與啟動時驗證的版本一致，若有變更須先執行 `uv run --quiet "<腳本>" check --committed` 並重讀設定。確認通過才派 waffle-reviewer 終審。
4. 測試或 CI 失敗，或審查判定**需修正**時，補齊規劃缺口或回派實作修正，按需重測並重做受影響的審查。同一根因跨派工最多自動修正兩次。記錄實際修正次數，重派時告知剩餘次數。等待、診斷、重現及有停止條件且經授權的例行恢復不計次。仍失敗、缺必要工具或權限、待人工判定或高風險操作未授權時，保留現場並回報。

### 任務驗收

- 核對受驗版本、核准範圍、非預期變更及符合任務的非空提交與差異。核准免提交時，確認驗證前後 HEAD 與工作樹狀態一致，且既有變更不影響結果。
- 派一位全新的 waffle-reviewer 在同一次任務審查中分別判定規格符合性與實作品質。兩者均須在正確版本通過。追查矛盾、遺漏與可疑證據，無須例行重做技術審查。確保逐項 TS 證據可存取，包含回報內文。證據不足、矛盾、不符、可能受變更影響或要求獨立複驗時，須重新驗證。
- 任務修正後，由全新 Reviewer 從原始起始 SHA 複審整項任務。重做受影響的整合檢查與終審。沿用同一根因的剩餘修正次數。任何階段待驗收時均暫停，恢復檢視權限或取得人工決策後，由全新 Reviewer 接續審查。單純等待不觸發修正也不計次。
- 所有要求、檢查及必要人工驗收均通過後，才可勾選並自動接續。有證據支持的否定結論若回答調查問題並符合停止條件和證據要求，也可完成調查任務。產品決策交由 Owner。

## 交付與接續

記錄通過終審的完整 SHA。每次交給 Deliver 前，將它與候選版本 HEAD 比對。若不同，檢視從受審 SHA 到 HEAD 的完整差異。只有成果、驗收條件和驗收證據都不受影響時，才可沿用終審結果。若有影響，重驗受影響的項目並複審。無法判斷影響時就停止。交給 Deliver 時提供受審與候選版本的 SHA，跨版本沿用終審結果時說明理由。

1. **送審。** 驗收與內部複審通過後，提交規劃與進度，保持 change 為 active。依 verification-before-completion 在此 SHA 驗證，執行 [waffle-deliver](../waffle-deliver/SKILL.zh-TW.md) 初次交付。若需整合基底，在功能分支整合、重驗並複審後再送審。
2. **合併前歸檔。** 等 Deliver 確認此 SHA 的初次 CI、必要審查及驗收均通過，無遠端時則確認本機整合條件已滿足。確認 HEAD 仍符合該 SHA 且工作樹乾淨。用 openspec-archive-change 同步規格並歸檔。檢查差異，只將本次 change 的規格同步與歸檔合為一筆獨立提交，記錄其 SHA。在最終 SHA 重跑相關檢查，再接續 Deliver，於原 PR/MR 或本機分支完成整合。

### 交付期間的修正

- 歸檔後若需修正或整合基底，先確認尚未整合，原 Session、工作樹、分支、基底 SHA 與 change ID 均相符，且工作樹乾淨。確認記錄的歸檔提交位於此分支且僅包含預期的規格同步與歸檔。撤銷或重複執行操作前，先核對 lifecycle 副作用。Git 無法撤銷外部副作用。
  上述檢查通過後才執行 `git revert <archive-commit-sha>`，不得改寫歷史。確認主規格與原 active change 已還原。派工前重查 OpenSpec status、changeRoot、產物、任務與 TS。若有疑慮、無法安全重跑 lifecycle、發生衝突或還原失敗，保留進度、停止並回報。不得重新初始化來繞過 Hook。
- 初次送審或 revert 後的修正都須保留原始需求、驗收參考與 TS ID。在同一份計畫重開受影響任務或新增修正任務，視需要增加回歸情境，重查對應與範圍授權。重新產生任務摘要，依原流程通過派工關卡、重測、執行 openspec-verify-change 並由唯讀 Reviewer 複審。同一根因跨交付嘗試仍最多自動修正兩次。回到原分支與原 PR/MR 的初次交付流程，通過後再歸檔。

### 接續

Assisted 和 Autonomous 交付一個 Feature 後就停止，即使是自動選案也不開新 Root Chat。

僅 Full-auto 在確認整合、釋放工作樹且仍有候選時，由宿主建立一個獨立 Root Chat。傳入專案路徑、可重讀的授權清單來源及模式，要求重讀文件、重選並占用一項。確認建立後結束本對話。無法建立或傳遞授權就回報並停止，不以子代理或本對話接續。

<!-- source-sha256: 77168cca1c9ea41d7718c329b515900955530eb085b6ae7b393556e5fed865db -->
