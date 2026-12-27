# Waffle Development Workflow

Codex Plugin 0.3.0。每個 Feature 由一個 Root Chat 協調，在獨立的 Git Worktree 和 Branch 完成交付。

**釐清需求 → OpenSpec 規劃 → 逐項製作與驗證 → 整體審查 → Git 交付**

## 安裝與使用

在此倉庫根目錄執行以下指令。若已註冊 `waffle-local`，先以 `codex plugin marketplace list` 確認來源指向此倉庫。

```sh
codex plugin marketplace add "$PWD"
codex plugin add waffle-workflow@waffle-local
```

在已初始化 Git 和 OpenSpec 的目標專案開新對話，確認可用 OpenSpec、Superpowers 與獨立唯讀審查代理。試用時輸入

> 使用 Waffle Workflow，以 Assisted 規劃登入功能，包含錯誤密碼和登入成功的驗收情境。計畫核准後實作並建立 Draft PR。

四個 Skill 由 Codex 執行。模型選擇、唯讀權限與 Full-auto 建立新對話依賴宿主能力。遠端交付需要相應平台工具與授權。新版不包含舊版 Hook 或常駐程序。

## 三個角色，四個 Skill

| Skill | 執行者 | 職責 |
| --- | --- | --- |
| `waffle-coordinator` | Coordinator（Root Chat） | 確認授權、管理 Worktree、規劃驗收、選工具、派工與追蹤進度。產品製作交給 Implementer。 |
| `waffle-implement` | Implementer | 在全新上下文完成一個 Task，測試、自審、提交並回報證據。不得擴大範圍、推送或合併。 |
| `waffle-review` | Reviewer | 在全新唯讀上下文審查計畫或整個 Feature，回報問題、依據與待驗項目。 |
| `waffle-deliver` | Coordinator | 檢查交付條件，執行 Git 操作並確認整合結果。 |

優先使用宿主原生派工及 Superpowers 的 `subagent-driven-development`。同一 Feature 預設逐項執行，不同 Feature 可平行。依成果、專案限制和可用能力選用 Skill、Plugin、MCP 或原生工具，不固定領域角色。共用 Blender、Unity 實例、資產或快取時，先確認目標與隔離範圍，無法隔離就排隊使用。

## 一個 Feature 怎麼跑

1. **接案**　核對授權、既有 Change、Branch 和 Worktree。新分支使用 `<type>/<id>-<short-name>`（如 `feat/fnd-01-bootstrap`）並建立獨立 Worktree，已被占用就跳過。需求有歧義才用 Grill Me，只有涉及產品取捨才詢問 Owner。
2. **規劃**　用 OpenSpec Propose 依專案 schema 產生文件。以 `tasks.md` 為唯一實作計畫，只加一份 `test-scenarios.md`。跨系統或高風險變更先做 Planning Review，再依模式核准。
3. **執行**　派工時提供工作目錄、Task、相關規格、TS 和驗證方法。程式一律用 Superpowers TDD，依序 RED、GREEN、Refactor。非程式成果按驗收條件製作。遇到異常用 systematic-debugging 查根因。提交前實跑驗證，回報 commit、TS、結果和證據位置。Coordinator 確認該項工作完成才勾選，跨 Task 的整合驗收保留到整體審查。
4. **驗收**　執行 OpenSpec Verify。Reviewer 對照原始需求、規格、全部 Task 與 TS，直接檢視整體成果。問題交回 Implementer 修正、重測並重新審查。必要項目未驗證或仍待人工判定時不得交付。
5. **交付**　驗收通過後在 Feature 分支執行 OpenSpec Archive，同步規格並提交。核對歸檔差異，對最終提交重跑相關檢查。若成果或規格實質改變，重新驗收。由 Coordinator 執行 Deliver。

每次宣告完成、提交或交付前都遵循 verification-before-completion。尚未執行的檢查標為「未驗證」，列出原因。同一根因最多自動修正兩次，跨派工累計。超限、缺必要能力或權限、遇到無法安全解決的衝突或未授權的高風險操作時，保留現場並說明需要的決策。

## 驗收只靠兩份文件串接

`openspec/changes/<id>/test-scenarios.md` 定義此 Change 內唯一的 TS，`tasks.md` 引用 ID。

```md
### TS-001 移動時播放走路動畫
- Given 貓咪在 Unity Play Mode 中待機
- When 持續輸入移動方向，再放開
- Then 貓咪沿指定方向移動並播放走路動畫，停止後回到待機
```

```md
- [ ] 1.1 製作待機與走路動畫
  - Tests: TS-001
- [ ] 1.2 實作移動與動畫切換
  - Tests: TS-001
```

規劃和終審時用 Skill 雙向核對。每項必要需求都有情境，每個 Task 引用至少一個有效 TS，可多對多。按需涵蓋正常、異常、邊界和復原，修錯必含回歸情境。

技術規格可量測。視覺、聲音與互動品質須對照參考和標準，實看、實聽或操作，按需檢查多角度預覽、錄影、Play Mode 或效能。檔案、差異、測試通過或自述不足以判定美術品質。缺少判準時交由 Owner 驗收。

## 模式與交付

| 模式 | 計畫 | 無 Remote | 有 Remote | 成功交付後 |
| --- | --- | --- | --- | --- |
| Assisted（預設） | Owner 核准 | 詢問合併 | 推送、開 PR/MR、合併各需確認 | 停止 |
| Autonomous | 需求清楚且無人工關卡就自動核准 | 自動合併 | 依設定與授權執行 | 停止 |
| Full-auto | 同 Autonomous | 自動合併 | 同 Autonomous | 新 Root Chat 接下一項 |

核准後自動執行至交付關卡，無須逐項確認。優先用原生 Git，PR/MR 與 CI 交給平台工具。合併前確認最新提交的必要審查、CI 和驗收均通過。收到修改要求就回到修正與複審。Draft 轉 Ready 需有授權。等待人工合併時保留 Worktree。確認已整合後依設定同步本地基底分支，僅釋放乾淨且屬於本次工作的 Worktree。

Full-auto 從 Owner 授權的 Roadmap、Backlog、TODO 或 OpenSpec Changes 按優先序挑選相依已滿足的工作，略過已完成或已占用項目。每次交付後由宿主建立獨立 Root Chat，只傳專案位置、授權清單來源與模式，由新對話重讀專案文件並重新核對占用。沒有可做項目或宿主無法建立新對話就停止。

## 唯一專案設定

`.waffle-workflow.toml` 可只寫第一行。以下為建議預設值，註解中的角色欄位可按需加入。

```toml
mode = "assisted"        # assisted | autonomous | full-auto

[remote]
push = false
request = "off"          # off | draft | ready
merge = false
sync_base = true

# [roles.implementer]     # coordinator | implementer | reviewer
# model = "<宿主模型名稱>"
# reasoning = "<宿主支援的等級>"
```

設定不擴張 Owner 授權。未指定模型或推理強度時沿用宿主預設。每個角色啟動時能取得實際資訊就核對，資訊不可見時依設定及宿主能力執行，明確不符就停止相關派工。Reviewer 必須能以唯讀權限檢視必要成果。

進度沿用 OpenSpec 核取方塊，證據沿用測試輸出、預覽與審查紀錄，交付狀態以 Git 和平台為準。首版不另寫排程器、解析器或資料庫。
