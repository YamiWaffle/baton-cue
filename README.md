# Waffle Flow

Codex Plugin 0.6.2。每個 Feature 由一個 Root Chat 協調，在獨立的 Git Worktree 和 Branch 完成交付。

**釐清需求 → OpenSpec 規劃 → 逐項製作、驗證與審查 → 整體審查 → Git 交付**

[繁中入門指南](docs/zh-TW/getting-started.md) · [互動教學](docs/zh-TW/getting-started.html)（下載後用瀏覽器開啟）

## 安裝與使用

首次安裝請在此倉庫根目錄執行以下指令。若已註冊 `waffle-local`，先用 `codex plugin marketplace list` 確認來源。來源正確且尚未安裝時只執行第二行，仍指向舊版時請依[入門指南](docs/zh-TW/getting-started.md)遷移。

```sh
codex plugin marketplace add "$PWD"
codex plugin add waffle-flow@waffle-local
```

先備妥 Git 與 `uv`。設定腳本透過 `uv` 使用 Python 3.11 以上與固定版本的 tomlkit，第一次執行可能需要連線下載。

在已初始化 Git 和 OpenSpec 的目標專案開新對話，確認可用 OpenSpec、Superpowers 及已登入的 Codex CLI，或宿主具備獨立唯讀審查能力。試用時輸入

> 使用 Waffle Flow，以 Assisted 模式開發貓咪移動功能。按住 WASD 時沿對應方向移動並播放走路動畫，放開後停止並回到待機。請先列出計畫與驗收情境，等我核准。

五個 Skill 由 Codex 執行。模型選擇、唯讀權限與 Full-auto 建立新對話依賴宿主能力。遠端交付需要相應平台工具與授權。派工檢查由 Codex Hook 執行，不需要常駐程序。

## 實作前的規劃檢查

安裝或更新後，在 Codex CLI 的 `/hooks` 或桌面版 Settings → Hooks 審閱並信任 [兩個 Hook](plugins/waffle-flow/hooks/hooks.json)。Hook 需要 PATH 中的 `python3`、Git 和 OpenSpec CLI（已測試 2.4.2，需支援 `status --json` 的 `changeRoot` 和 `artifactPaths`）。若宿主未載入 Hook，請先停止派工。Hook 依 `agent_type` 辨識 `waffle-implementer`。缺少此欄位時，以訊息首行的 `waffle-implementer` 辨識。已綁定的 Session 也會檢查缺少角色欄位且符合下述名稱格式的派工。Hook 無法阻擋其他角色直接寫檔。

1. Coordinator 在功能工作樹單獨執行 `uv run --quiet "<config.py 絕對路徑>" init --base <原始基底完整 SHA>`。PostToolUse 讀取成功輸出的 JSON，將工作樹、分支與基底寫到 Plugin 資料目錄的 `sessions/`，以 Session ID 的雜湊分檔。續辦既有計畫可在同一指令末尾加 `--change <id>`。
2. 首次派發時，PreToolUse 比較基底與目前檔案，包含已提交、暫存、未暫存和未追蹤的變更，排除 archive。未指定既有計畫時必須恰有一個候選。使用 change ID 將連字號換成底線並接上雙底線作為派工名稱開頭，例如 `add-title` 對應 `add_title__task1`。候選衝突或名稱不符時停止，核對工作樹與計畫，不要刪除其他工作來通過檢查。
3. 每次派發重新確認分支、基底、OpenSpec schema 所列文件、非空的 `tasks.md` 與 `test-scenarios.md`。先核對頂部群組目錄，每項任務只列一次且編號首段須符合群組。每個任務須有唯一的 `### Task N: 標題`、一個同編號核取方塊及縮排的 `- Tests:`，情境編號須唯一、存在且全部有對應。Hook 檢查結構，情境品質與核准仍由原流程負責。通過後綁定該 change，交付移除工作樹後由 PostToolUse 清除綁定。

## Skill 語言與打包

安裝時只載入 [英文版 SKILL.md](plugins/waffle-flow/skills)。[繁中翻譯](docs/zh-TW/skills) 以 `SKILL.zh-TW.md` 保存，供維護時對照。譯文中的文件連結相對於譯文所在目錄，執行指令時的 Skill 路徑以已安裝的英文版為準。

新增、修改、刪除、移動或改名時，依 [AGENTS.md](AGENTS.md) 同步兩個版本。執行 `python3 -B tests/test_skill_sync.py` 檢查檔案配對、名稱及英文來源版本。翻譯並核對語意後，將檢查輸出的 `<!-- source-sha256: … -->` 放在對應繁中檔的最後一行。檢查不會自動翻譯或判斷語意。

在倉庫根目錄執行以下指令，通過同步檢查後，將目前工作區中已納入 Git 追蹤的 Marketplace 清單與 Plugin 檔案打包。新增 Skill 時先將英文版加入 Git。解壓縮後可從解壓目錄依上方步驟安裝。

```sh
python3 -B tests/test_skill_sync.py &&
git ls-files .agents/plugins/marketplace.json plugins/waffle-flow | zip -q -X -@ - > waffle-flow.zip
```

## 三個角色，五個 Skill

| Skill | 執行者 | 職責 |
| --- | --- | --- |
| `waffle-coordinator` | Coordinator（Root Chat） | 確認授權、管理 Worktree、維護任務與情境的對應、選工具、派工與追蹤進度。產品製作交給 Implementer。 |
| [`waffle-test-designer`](plugins/waffle-flow/skills/waffle-test-designer/SKILL.md) | Coordinator（可委派） | 從需求與規格設計驗收情境，維護 TS 編號，回報覆蓋缺口與待決問題。 |
| `waffle-implementer` | Implementer | 在全新上下文完成一個 Task，測試、自審、依核准計畫提交並回報證據。不得擴大範圍、推送或合併。 |
| `waffle-reviewer` | Reviewer | 在全新唯讀上下文審查計畫、單一任務或整個 Feature，回報問題、依據與待驗項目。 |
| `waffle-deliver` | Coordinator | 檢查交付條件，執行 Git 操作並確認整合結果。 |

優先使用宿主原生派工及 Superpowers 的 `subagent-driven-development`。同一 Feature 預設逐項執行，不同 Feature 可平行。依成果、專案限制和可用能力選用 Skill、Plugin、MCP 或原生工具，不固定領域角色。共用 Blender、Unity 實例、資產或快取時，先確認目標與隔離範圍，無法隔離就排隊使用。

## Reviewer 唯讀派工

宿主能單獨強制並確認 Reviewer 唯讀時，優先用原生子代理。若子代理繼承可寫權限，Coordinator 依[派工程序](docs/zh-TW/skills/waffle-coordinator/references/delegation.zh-TW.md)同步執行 [reviewer.py](plugins/waffle-flow/scripts/reviewer.py)，每次以全新 `codex exec` 審查。無須常駐程序或新增 TOML 欄位。啟動 CLI 需要登入、模型額度、連線與工作階段儲存權限，外層宿主可能要求核准啟動。

- 腳本直接提供已安裝的 Reviewer 技能，關閉 Apps、外掛、MCP 和巢狀派工，以唯讀沙盒執行且不允許提權。需使用外部工具的驗證由 Coordinator 提供隔離產生的證據。
- 腳本核對 CLI 啟動資訊（已測試 Codex CLI 0.179.0）、受審工作樹、分支、完整 HEAD SHA 及 JSON 欄位。無法確認唯讀或 CLI 輸出格式不相容時停止。預設審查逾時為 900 秒，可用 `--timeout` 指定秒數。
- 標準輸出為審查報告，工作階段資訊與錯誤送至標準錯誤。結束碼 0 也可能是 `fixes required` 或 `pending acceptance`。Coordinator 仍須核對證據與判定。

執行 `python3 -B evals/regression/reviewer.py` 會實際使用模型與本機 Codex 工作階段紀錄。測試在臨時 Git 倉庫比對相同檔案在沙盒外及 Reviewer 內能否取得寫入權限，全程不寫入測試檔內容。

## 一個 Feature 怎麼跑

1. **接案**　核對授權、既有 Change、Branch 和 Worktree。新分支使用 `<type>/<id>-<short-name>`（如 `feat/fnd-01-bootstrap`）並建立獨立 Worktree。開工前若發現項目已被占用，自動選案時須另選符合條件的項目，無合適項目就停止。若由 Owner 指定該項目，則回報衝突並停止。不得接管他人的 Worktree。需求有歧義才用 Grill Me，只有涉及產品取捨才詢問 Owner。
2. **規劃**　所有模式都在已綁定的功能工作樹中直接使用 OpenSpec CLI，依專案 schema 的指示產生文件。規劃時不得呼叫 `openspec-propose`。Coordinator 預設直接使用 `waffle-test-designer` 撰寫或更新 `test-scenarios.md`，再將 TS 編號填入唯一實作計畫 `tasks.md`。複雜或高風險變更可沿用 Coordinator 設定委派情境設計。凡新增或改變產品或工具行為（含修錯）、跨系統或高風險的計畫，在所有模式下都須通過 Planning Review 才能核准或派工。
3. **執行**　派工時提供工作目錄、Task、相關規格、TS 和驗證方法。產品與可重複使用工具的行為變更遵循 Superpowers TDD，修錯先用回歸測試重現。純重構前後執行行為保護測試。一次性腳本、實驗及非程式成果依用途驗證。原因不明的異常用 systematic-debugging 查根因。逐項回報 TS、受驗版本、結果及證據。每項任務（含免提交、調查及修正）均由一位全新唯讀 Reviewer 分別判定規格符合性與實作品質。兩者通過後，Coordinator 核對版本、審查結果及必要人工驗收才勾選。這道關卡由 Skill 規範，Hook 不追蹤審查狀態。跨 Task 的整合驗收保留到整體審查。
4. **驗收**　執行 OpenSpec Verify。Reviewer 對照原始需求、規格、全部 Task 與 TS，直接檢視整體成果。確認缺失時交回 Implementer 修正、重測，由全新 Reviewer 複審整項任務並重做受影響的終審。環境受限或待人工決策時暫停，等待不計入修正次數。必要項目未驗證或仍待人工判定時不得交付。
5. **交付**　Coordinator 記錄通過終審的完整 SHA，提交規劃與進度後執行 Deliver 初次檢查。通過後才同步規格並歸檔，獨立提交後重跑相關檢查，再由 Deliver 完成整合。

初次規劃或續辦時依 [OpenSpec 產物流程](docs/zh-TW/skills/waffle-coordinator/references/openspec.zh-TW.md) 核對根目錄與相依順序。終審通過或接續交付時，依[交付流程](docs/zh-TW/skills/waffle-coordinator/references/delivery.zh-TW.md)處理送審、歸檔及修正。等待簽核時記錄候選 SHA，版本變動後重查簽核適用性。歸檔後修正或整合基底前，先確認外部副作用能否安全重播。

每次交付前，Coordinator 比對受審 SHA 與候選 SHA。若不同，檢視完整差異，確認成果、驗收條件與驗收證據均不受影響才可說明理由並沿用終審結果。有影響就重驗受影響項目並複審，無法判斷就停止。Deliver 核對兩個 SHA 和沿用理由，本機只快轉至確認的候選 SHA，遠端以該 SHA 作為 PR/MR 合併條件。

每次宣告完成、提交或交付前都遵循 verification-before-completion。尚未執行的檢查標為「未驗證」，列出原因。只有核准任務明定不變更版本庫且免提交，才免除 Implementer 暫存與提交的權限預檢及提交要求。這類任務須記錄驗證前後的完整 HEAD SHA 與工作樹狀態，既有修改可能影響結果時先暫停。同一根因最多自動修正兩次，跨派工累計。等待、診斷、重現與經授權且有停止條件的例行恢復不計次。超限、缺必要能力或權限、遇到無法安全解決的衝突或未授權的高風險操作時，保留現場並說明需要的決策。

## 驗收只靠兩份文件串接

`openspec/changes/<id>/test-scenarios.md` 定義此 Change 內唯一的 TS，`tasks.md` 引用 ID。詳見[任務計畫格式](docs/zh-TW/skills/waffle-coordinator/references/task-plan-format.zh-TW.md)。

```md
### TS-001 按住 W 前進，放開後回到待機
- 需求來源：貓咪移動規格「WASD 移動與動畫」
- Given 貓咪在 Unity Play Mode 中待機
- When 按住 W，再放開
- Then 按住時貓咪向前移動並播放走路動畫，放開後停止移動並回到待機
```

```md
## Task Groups

| 群組 | 名稱 | 任務 |
|---|---|---|
| 1 | 控制貓咪行走 | 1.1 |

## Tasks

### Task 1.1: 按住 W 讓貓咪前進，放開後停下

- [ ] 1.1 按住 W 前進並播放走路動畫，放開後停止並回到待機
  - Tests: TS-001

**Outcome:** 玩家按住 W 時看見貓咪向前走，放開後貓咪停在原地並回到待機。
```

**依功能分組，依情境拆任務。** 同一個情境的輸入、規則、畫面、串接與測試都寫進同一個 Task 的 Steps。規劃審查逐項確認「如果取消後續所有任務，這項行為還能獨立驗收嗎？」若必須等後續任務補畫面或串接，Reviewer 判定 `fixes required`，重新切分後複審。

每個切片交付時都須維持既有業務規則。例如購買不得透支，第一項開放購買的任務就要驗證餘額不足時不扣款、不發道具，後續可再改善錯誤提示。Planning Review 逐項推演交付狀態，缺少防護或同一任務的反例檢查就退回修正。Task Review 再核對受審版本的實測證據。

每項 Tests 後的下一個非空行須有且只有一項聲明。行為任務用 `**Outcome:**` 寫出使用者操作與可觀察的結果。只有不改變行為的獨立工作可用 `**Exception:**` 說明無法納入切片的原因，並在 Verification 列出獨立驗收方法。派工 Hook 檢查聲明格式，Reviewer 檢查內容。續辦舊計畫也須補上聲明並重新切分未完成的水平任務。

以上節錄任務與 TS 對應。每項另寫 Files、Interfaces、Steps、Verification，步驟用一般編號以免 OpenSpec 重複計數。簡單任務可每欄一行，按需補 Depends On、Preconditions、Rollback、Baseline、Acceptance。

即使只有一組也保留 `## Task Groups` 和 `## Tasks`。同組多項用 `1.1、1.2` 或 `1.1, 1.2` 列出。續辦舊計畫時將穿插的群組標題移入頂部表格，補齊任務標題，保留編號、勾選狀態與 TS。派工前用完整編號（如 `1.1`）執行 Superpowers `task-brief`。每份摘要共用目錄，僅執行指定任務。

上例只示範 W 鍵。其餘方向也要涵蓋。若規格未定義同時按下 W 和 S 的結果，先列為待決問題，交由 Owner 釐清。

修訂時保留行為未變的 TS 編號，不重用已停用的編號。Coordinator 同步更新任務引用，Reviewer 在各階段獨立核對受審範圍內的語意對應。規劃審查只確認驗收設計，不要求後續才產生的成果。每項必要需求都有情境，每個情境都能回查需求來源且有任務覆蓋，每個 Task 引用至少一個有效 TS，可多對多。按需涵蓋正常、異常、邊界和復原，修錯必含回歸情境。

技術規格可量測。視覺、聲音與互動品質須對照參考和標準，實看、實聽或操作，按需檢查多角度預覽、錄影、Play Mode 或效能。檔案、差異、測試通過或自述不足以判定美術品質。缺少判準時交由 Owner 驗收。

## 模式與交付

| 模式 | 計畫 | 無 Remote | 有 Remote | 成功交付後 |
| --- | --- | --- | --- | --- |
| Assisted（預設） | Owner 核准 | 詢問合併 | 推送、開 PR/MR、合併各需確認 | 停止 |
| Autonomous | 需求清楚且無人工關卡就自動核准 | 自動合併 | 依設定與授權執行 | 停止 |
| Full-auto | 同 Autonomous | 自動合併 | 同 Autonomous | 新 Root Chat 接下一項 |

核准後自動執行至交付關卡，無須逐項確認。優先用原生 Git，PR/MR 與 CI 交給平台工具。合併前確認最新提交的必要審查、CI 和驗收均通過。收到修改要求就回到修正與複審。Draft 轉 Ready 需有授權。等待人工合併時保留 Worktree。確認已整合後依設定同步本地基底分支，僅釋放乾淨且屬於本次工作的 Worktree。

三種模式都會依上下文判斷選案意圖。想開始下一項工作但沒指定項目時，Waffle Flow 會自動選案，沿用目前模式與核准規則。例如可以這樣說。

- 使用 Waffle Flow，開始下一個 Feature
- 從 Backlog 挑一個開始
- Start the next feature

自動選案時，從 Owner 授權的 Roadmap、Backlog、TODO 或 OpenSpec Changes 按優先序挑選相依已滿足的工作，略過已完成或已占用項目。沒有合適項目就停止。

Assisted 和 Autonomous 每次只做一個 Feature，交付後停止。只有 Full-auto 在確認整合、釋放 Worktree 且仍有候選時，才由宿主建立獨立 Root Chat，只傳專案位置、授權清單來源與模式，由新對話重讀專案文件並重新核對占用。宿主無法建立新對話或傳遞授權時就停止。

## 每個專案都要有完整設定

每個使用 Waffle Flow 的 Git 專案都要在根目錄提交 `.waffle-flow.toml`。唯一範本是 [defaults.toml](plugins/waffle-flow/scripts/defaults.toml)。Coordinator 選案前按需查詢模式，在功能工作樹執行一次 `init` 完成初始化與驗證，讀取一次設定。派工只傳各角色必要資訊。設定變更時重新驗證。新欄位隨範本更新自動補齊。設定變更須在終審前納入功能分支提交，交付時再次比對 HEAD。

手動操作時，在目標工作樹執行下列指令，將路徑換成已安裝的 Plugin 位置。

```sh
config="/path/to/waffle-flow/scripts/config.py"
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

## 實跑 Evals

[評估指南](evals/README.md) 說明 19 個回歸案例、Hook 與 Reviewer 測試，以及兩種五角色端到端流程與 23 組有無 Skill 的對照評估。歷次正式報告存放於 `evals/reports/`，可直接查閱 [0.6.1 與 0.6.0 同題比較](evals/reports/0.6.1/comparison.md)。原始執行紀錄留在本機的 `evals/results/`。
