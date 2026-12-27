---
name: waffle-coordinator
description: 使用者指定 Waffle Workflow 規劃或交付功能、修錯、製作資產，或要求 Waffle Full-auto 接續已授權清單時，由 Root Chat 使用。
---

# 協調一個 Feature

只協調、編寫規格、管理 Git 與驗收。每個 Feature 一個獨立 Root Chat。以下同名 Skill 均使用本 Plugin 版本。

## 起點

- 讀取專案根目錄唯一的 `.waffle-workflow.toml`。本次 Owner 明示選項優先，其次為專案值，缺省 `mode = "assisted"`。有效模式為 `assisted`、`autonomous`、`full-auto`。交付設定由 [Deliver](../waffle-deliver/SKILL.md) 判讀。設定不授予額外權限，遇到無效設定先釐清受影響的操作。
- 讀取 `[roles.coordinator]`、`[roles.implementer]`、`[roles.reviewer]` 下可選的 `model` 和 `reasoning`。未指定沿用宿主預設。啟動各角色時套用支援的設定並核對可見的實際角色、模型及推理強度。資訊不可見時按宿主能力繼續，不宣稱已核實。明確不符就停止該派工。只回報差異。
- 確認 Owner 授權的需求、驗收參考、基底分支及交付目標。先查專案文件，仍有需求歧義才用 grilling（Grill Me）。遇到產品取捨才問 Owner。
- Full-auto 從已授權來源（Roadmap、Backlog、TODO 或 OpenSpec Changes）依優先序選相依已滿足的項目。對照已整合紀錄、進行中 PR、Branch 和 Worktree 排除完成或占用者。無候選即停止。
- 執行 `git status --short --branch`、`git worktree list --porcelain` 及 `git remote -v`。使用穩定的 Change ID，記下基底 SHA。以 `git worktree add -b codex/<id> <新路徑> <基底>` 建立獨立工作樹。建立時若被搶先占用，Full-auto 重選，單項則回報。不得強制接管。續作只復用已確認屬於本對話的工作樹。後續操作限定於該絕對路徑，保留無關變更。

## 規劃與派工

1. 新變更用 openspec-propose，既有變更讀取現況。遵循專案 schema，只用 `openspec/changes/<id>/tasks.md` 作為正式計畫。在同目錄建立 `test-scenarios.md`，例如

   `### TS-001 錯誤密碼`

   `Given 帳號有效，When 密碼錯誤，Then 顯示錯誤且不建立登入狀態。`

   在每個原生任務核取方塊下縮排加入 `- Tests: TS-001, TS-002`。核對 ID 在 Change 內唯一、引用都存在、每項必要需求及每個情境都有任務覆蓋。按需涵蓋正常、異常、邊界、復原。修錯必有回歸情境。非程式成果寫明參考、品質標準及檢視方式。
2. 跨系統或高風險變更先派 waffle-review 做計畫審查，修訂後複審。Assisted 取得 Owner 計畫核准才開始。其他模式在需求明確且無人工關卡時自動核准。範圍改變須重新核對授權。
3. 依 Superpowers subagent-driven-development 的隔離與派工方式，逐項用宿主原生工具建立全新上下文（支援時 `fork_turns="none"`）。不要另建計畫或巢狀派工。按任務挑選可用專業 Skill、Plugin、MCP 與驗證工具。確認外部應用的實例、專案路徑、資產和快取，無法隔離就排隊獨占使用。
4. 指派 waffle-implement，傳入絕對路徑、分支、核准的任務與邊界、必要規格、TS、工具和驗證指令。核對回報的 commit、差異和實測證據，符合該項責任才勾選。跨任務驗收留到整合時實測。自動接續，不逐項請示。

## 整體驗收與交接

- 執行 openspec-verify-change，派全新、宿主限制為唯讀的 Reviewer 使用 waffle-review。提供原始需求、驗收參考、Change 路徑、基底與待審 SHA、證據位置。計畫審查也使用相同權限。若無法提供必要隔離或唯讀能力，停止該步。
- 測試、審查或 CI 發現問題就回派修正，重跑受影響驗證並複審。以現有回報累計同一根因，最多自動修正兩次。仍失敗、缺必要工具或權限、需要人工判定或未授權的高風險操作時，保留現場並回報阻塞點。
- 全部必要項目通過才用 openspec-archive-change 同步規格並歸檔。檢查歸檔差異，驗證後提交本次規劃、進度及歸檔變更。若成果或規格有實質變動，重新驗收。依 verification-before-completion 在最終 SHA 重跑相關檢查，交由 waffle-deliver 執行。
- 只在 Full-auto 已確認整合並釋放工作樹且仍有候選時，使用宿主建立一個全新獨立 Root Chat，傳入專案路徑、可重新讀取的授權清單來源及 Full-auto 模式，要求重讀文件、重選並占用一項。確認建立後結束本對話。若無法建立或無法傳遞必要授權，回報進度並停止，勿以子代理或本對話代替。
