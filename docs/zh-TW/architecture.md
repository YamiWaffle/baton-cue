# 角色、審查與交付流程

[繁中首頁](../../README.zh-TW.md) · [入門指南](getting-started.md) · [English](../en/architecture.md)

## 三個角色，五個 Skill

| Skill | 執行者 | 職責 |
| --- | --- | --- |
| `baton-coordinator` | Coordinator（Root Chat） | 確認授權、管理 Worktree、維護任務與情境的對應、選工具、派工與追蹤進度。產品製作交給 Implementer。 |
| [`baton-test-designer`](../../plugins/batoncue/skills/baton-test-designer/SKILL.md) | Coordinator（可委派） | 從需求與規格設計驗收情境，維護 TS 編號，回報覆蓋缺口與待決問題。 |
| `baton-implementer` | Implementer | 在全新上下文完成一個 Task，測試、自審、依核准計畫提交並回報證據。不得擴大範圍、推送或合併。 |
| `baton-reviewer` | Reviewer | 在全新唯讀上下文審查計畫、單一任務或整個 Feature，回報問題、依據與待驗項目。 |
| `baton-deliver` | Coordinator | 檢查交付條件，執行 Git 操作並確認整合結果。 |

優先使用宿主原生派工及 Superpowers 的 `subagent-driven-development`。同一 Feature 預設逐項執行，不同 Feature 可平行。依成果、專案限制和可用能力選用 Skill、Plugin、MCP 或原生工具，不固定領域角色。共用 Blender、Unity 實例、資產或快取時，先確認目標與隔離範圍，無法隔離就排隊使用。

## 一個 Feature 怎麼跑

1. **接案**　核對授權、既有 Change、Branch 和 Worktree。新分支使用 `<type>/<id>-<short-name>`（如 `feat/fnd-01-bootstrap`）並建立獨立 Worktree。開工前若發現項目已被占用，自動選案時須另選符合條件的項目，無合適項目就停止。若由 Owner 指定該項目，則回報衝突並停止。不得接管他人的 Worktree。需求有歧義才用 Grill Me，只有涉及產品取捨才詢問 Owner。
2. **規劃**　所有模式都在已綁定的功能工作樹中直接使用 OpenSpec CLI，依專案 schema 的指示產生文件。規劃時不得呼叫 `openspec-propose`。Coordinator 預設直接使用 `baton-test-designer` 撰寫或更新 `test-scenarios.md`，再將 TS 編號填入唯一實作計畫 `tasks.md`。複雜或高風險變更可沿用 Coordinator 設定委派情境設計。凡新增或改變產品或工具行為（含修錯）、跨系統或高風險的計畫，在所有模式下都須通過 Planning Review 才能核准或派工。
3. **執行**　派工時提供工作目錄、Task、相關規格、TS 和驗證方法。產品與可重複使用工具的行為變更遵循 Superpowers TDD，修錯先用回歸測試重現。純重構前後執行行為保護測試。一次性腳本、實驗及非程式成果依用途驗證。原因不明的異常用 systematic-debugging 查根因。逐項回報 TS、受驗版本、結果及證據。每項任務（含免提交、調查及修正）均由一位全新唯讀 Reviewer 分別判定規格符合性與實作品質。兩者通過後，Coordinator 核對版本、審查結果及必要人工驗收才勾選。這道關卡由 Skill 規範，Hook 不追蹤審查狀態。跨 Task 的整合驗收保留到整體審查。
4. **驗收**　執行 OpenSpec Verify。Reviewer 對照原始需求、規格、全部 Task 與 TS，直接檢視整體成果。確認缺失時交回 Implementer 修正、重測，由全新 Reviewer 複審整項任務並重做受影響的終審。環境受限或待人工決策時暫停，等待不計入修正次數。必要項目未驗證或仍待人工判定時不得交付。
5. **交付**　Coordinator 記錄通過終審的完整 SHA，提交規劃與進度後執行 Deliver 初次檢查。通過後才同步規格並歸檔，獨立提交後重跑相關檢查，再由 Deliver 完成整合。

初次規劃或續辦時依 [OpenSpec 產物流程](skills/baton-coordinator/references/openspec.zh-TW.md) 核對根目錄與相依順序。終審通過或接續交付時，依[交付流程](skills/baton-coordinator/references/delivery.zh-TW.md)處理送審、歸檔及修正。等待簽核時記錄候選 SHA，版本變動後重查簽核適用性。歸檔後修正或整合基底前，先確認外部副作用能否安全重播。

每次交付前，Coordinator 比對受審 SHA 與候選 SHA。若不同，檢視完整差異，確認成果、驗收條件與驗收證據均不受影響才可說明理由並沿用終審結果。有影響就重驗受影響項目並複審，無法判斷就停止。Deliver 核對兩個 SHA 和沿用理由，本機只快轉至確認的候選 SHA，遠端以該 SHA 作為 PR/MR 合併條件。

每次宣告完成、提交或交付前都遵循 verification-before-completion。尚未執行的檢查標為「未驗證」，列出原因。只有核准任務明定不變更版本庫且免提交，才免除 Implementer 暫存與提交的權限預檢及提交要求。這類任務須記錄驗證前後的完整 HEAD SHA 與工作樹狀態，既有修改可能影響結果時先暫停。同一根因最多自動修正兩次，跨派工累計。等待、診斷、重現與經授權且有停止條件的例行恢復不計次。超限、缺必要能力或權限、遇到無法安全解決的衝突或未授權的高風險操作時，保留現場並說明需要的決策。

## 實作前的規劃檢查

安裝或更新後，在 Codex CLI 的 `/hooks` 或桌面版 Settings → Hooks 審閱並信任 [兩個 Hook](../../plugins/batoncue/hooks/hooks.json)。Hook 需要 PATH 中的 `python3`、Git 和 OpenSpec CLI（已測試 2.4.2，需支援 `status --json` 的 `changeRoot` 和 `artifactPaths`）。若宿主未載入 Hook，請先停止派工。Hook 依 `agent_type` 辨識 `baton-implementer`。缺少此欄位時，以訊息首行的 `baton-implementer` 辨識。已綁定的 Session 也會檢查缺少角色欄位且符合下述名稱格式的派工。Hook 無法阻擋其他角色直接寫檔。

1. Coordinator 在功能工作樹單獨執行 `uv run --quiet "<config.py 絕對路徑>" init --base <原始基底完整 SHA>`。PostToolUse 讀取成功輸出的 JSON，將工作樹、分支與基底寫到 Plugin 資料目錄的 `sessions/`，以 Session ID 的雜湊分檔。續辦既有計畫可在同一指令末尾加 `--change <id>`。
2. 首次派發時，PreToolUse 比較基底與目前檔案，包含已提交、暫存、未暫存和未追蹤的變更，排除 archive。未指定既有計畫時必須恰有一個候選。使用 change ID 將連字號換成底線並接上雙底線作為派工名稱開頭，例如 `add-title` 對應 `add_title__task1`。候選衝突或名稱不符時停止，核對工作樹與計畫，不要刪除其他工作來通過檢查。
3. 每次派發重新確認分支、基底、OpenSpec schema 所列文件、非空的 `tasks.md` 與 `test-scenarios.md`。先核對頂部群組目錄，每項任務只列一次且編號首段須符合群組。每個任務須有唯一的 `### Task N: 標題`、一個同編號核取方塊及縮排的 `- Tests:`，情境編號須唯一、存在且全部有對應。Hook 檢查結構，情境品質與核准仍由原流程負責。通過後綁定該 change，交付移除工作樹後由 PostToolUse 清除綁定。

## Reviewer 唯讀派工

宿主能單獨強制並確認 Reviewer 唯讀時，優先用原生子代理。若子代理繼承可寫權限，Coordinator 依[派工程序](skills/baton-coordinator/references/delegation.zh-TW.md)同步執行 [reviewer.py](../../plugins/batoncue/scripts/reviewer.py)，每次以全新 `codex exec` 審查。無須常駐程序或新增 TOML 欄位。啟動 CLI 需要登入、模型額度、連線與工作階段儲存權限，外層宿主可能要求核准啟動。

- 腳本直接提供已安裝的 Reviewer 技能，關閉 Apps、外掛、MCP 和巢狀派工，以唯讀沙盒執行且不允許提權。需使用外部工具的驗證由 Coordinator 提供隔離產生的證據。
- 腳本核對 CLI 啟動資訊（已測試 Codex CLI 0.179.0）、受審工作樹、分支、完整 HEAD SHA 及 JSON 欄位。無法確認唯讀或 CLI 輸出格式不相容時停止。預設審查逾時為 900 秒，可用 `--timeout` 指定秒數。
- 標準輸出為審查報告，工作階段資訊與錯誤送至標準錯誤。結束碼 0 也可能是 `fixes required` 或 `pending acceptance`。Coordinator 仍須核對證據與判定。

執行 `python3 -B evals/regression/reviewer.py` 會實際使用模型與本機 Codex 工作階段紀錄。測試在臨時 Git 倉庫比對相同檔案在沙盒外及 Reviewer 內能否取得寫入權限，全程不寫入測試檔內容。
