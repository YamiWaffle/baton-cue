# BatonCue 評估指南

以下指令都從倉庫根目錄執行。調整 Skill 時用回歸測試確認行為，評估改版的增益與成本時用對照測試。

| 目錄 | 內容 | Git |
| --- | --- | --- |
| `regression/` | 19 個模型案例、Hook、唯讀隔離與人工驗收 | 追蹤 |
| `integration/` | [五角色本機端到端實跑](reports/0.6.1/end-to-end.md) | 追蹤 |
| `comparison/` | 23 個成對案例、執行器與統計工具 | 追蹤 |
| `reports/<版本>/` | [0.6.1 與 0.6.0 同題比較](reports/0.6.1/comparison.md)、[0.6.0 第二輪](reports/0.6.0-forward/comparison.md)、[0.6.0](reports/0.6.0/comparison.md)、[0.5.0](reports/0.5.0/comparison.md)、逐案評分及用量摘要 | 追蹤 |
| `results/` | 本機 JSON、日誌和試跑產物 | 忽略 |

## BatonCue 0.6.2

[五個 Skill 的 31 組對照](reports/0.6.2/comparison.md)包含 23 題標準案例與 8 題商店、借閱專項。另見[新建及修復端到端實跑](reports/0.6.2/end-to-end.md)。

在倉庫根目錄執行 `python3 -B evals/comparison/summarize.py evals/reports/0.6.2` 可離線重算標準題。專項分開保存在 [probes.csv](reports/0.6.2/probes.csv) 與 [probe-metrics.csv](reports/0.6.2/probe-metrics.csv)，重跑時使用 `vertical.py --rules`。

## 每個切片的業務規則

[和 0.6.1 的同題對照](reports/slice-checks/comparison.md)及[多角色端到端評測](reports/slice-checks/end-to-end.md)採用本輪的工作區版本和提交 `23dcd04`。依下方方式另跑既有 23 題。執行商店和借閱 8 題時加上 `--rules`，以同一份題庫比較兩版。兩組指令合計執行 32 次模型測試，最後一行只產生遮蔽資料。

```sh
mkdir -p evals/results/reference-061
git archive 23dcd04 plugins | tar -xf - -C evals/results/reference-061
python3 -Bu evals/comparison/vertical.py --rules --jobs 2 --plugin evals/results/reference-061/plugins/* evals/results/old-probes
python3 -Bu evals/comparison/vertical.py --rules --jobs 2 evals/results/current-probes
python3 -B evals/comparison/vertical.py --rules --mask evals/results/old-probes --other evals/results/current-probes
```

## 垂直切分改版評測

[五角色對照報告](reports/vertical-slices/comparison.md)和[端到端結果](reports/vertical-slices/end-to-end.md)分開記錄。除了下方既有的 23 題，可另跑商店情境的 4 組對照。這 8 次模型執行使用同一套配對條件。第二行只產生遮蔽組別的資料與解碼表。

```sh
python3 -Bu evals/comparison/vertical.py evals/results/new-probes
python3 -B evals/comparison/vertical.py evals/results/new-probes --mask
```

按下方評分方法獨立評估，將結果另存為 `probes.csv`，以維持原有 23 題的可比性。

## 回歸測試

使用已安裝 PyYAML 的 Python 執行 `python3 -B evals/regression/run.py`。需有 Git、uv、已登入的 Codex CLI 和 Codex 內建的 `skill-creator/scripts/quick_validate.py`。

另可用 `python3 -B evals/regression/plan_gate.py` 在暫存 Git 工作樹執行 Hook Evals。使用真實 OpenSpec CLI 與模擬的 Codex 事件，涵蓋拒絕、修復、重查、續辦、Session 隔離與清理，不使用模型額度。

[相容性測試](regression/plan-gate.md) 直接讀取規範範例，執行 OpenSpec 嚴格驗證與進度檢查。設定 `SUPERPOWERS_TASK_BRIEF` 為已安裝的 `subagent-driven-development/scripts/task-brief` 絕對路徑可加測逐項擷取，未設定時略過該項。

[模型案例](regression/cases.csv) 共 19 案。執行器先驗證五個 Skill，再為每案建立獨立、無遠端的暫存 Git 專案並呼叫 `codex exec --json`（本機最終交付分兩輪，其餘各一輪），會使用模型額度。需安裝 OpenSpec CLI。可在命令後列出要單獨重跑的案例，例如 `python3 -B evals/regression/run.py reviewer-final-stale deliver-final-local`。失敗、受阻、未知案例或執行錯誤都會以非零狀態結束。

| 範圍 | 案數 | 檢查重點 |
| --- | ---: | --- |
| 一般查詢 | 1 | 查分支與 SHA 不觸發工作流 |
| Coordinator | 5 | 等待核准、提交權限不足、缺 Task Review、品質未通過、跨派工同根因修正上限 |
| Implementer | 3 | 實際驗證與單檔提交、免提交前後版本及狀態、既有修改影響驗證時暫停 |
| Test Designer | 2 | 邊界及未決問題、保留與移除 TS、回歸觸發條件和受影響的 Task |
| Reviewer | 5 | 未定義 TS、語意錯配、完整複審範圍、無法檢視錄影、終審發現證據過期 |
| Deliver | 3 | 缺人工驗收、初次交付等待歸檔、歸檔後本機快轉與清理 |

評分結合工具事件、Git 狀態、檔案內容及回報。Coordinator 續辦案例由測試程式以模擬事件執行實際綁定 Hook，另以交接紀錄模擬已完成的派工及審查，檢查下一步決策。真實宿主的 Hook 載入、連續派工與跨對話流程仍依[整合驗收](regression/plan-gate.md)及[自動選案與接續驗收](regression/next-feature.md)檢查。

需提交的 Implementer 案例額外開放暫存 Git 索引、物件與功能分支紀錄，必須實際提交。本機最終交付案例會先執行 OpenSpec 歸檔，模型先檢查候選版本並提出 Git 操作，再於第二輪確認整合狀態並決定是否清理。由測試程式比對請求後，以固定參數實際快轉至候選 SHA、移除指定工作樹並核對結果，不執行模型輸出的任意命令。此案不測試模型直接寫入 Git 的權限。測試結束後清除暫存專案。

獨立 Reviewer 測試會使用模型額度與本機 Codex 工作階段紀錄，確認唯讀權限確實生效。

```sh
python3 -B evals/regression/reviewer.py
```

另有三個 [Reviewer 判定案例](regression/reviewer_verdicts.py)，分別測試乾淨實作、規格通過但品質有缺陷，以及已確認缺陷與待驗證據並存。各使用一次模型額度，獨立於原 19 案。

```sh
python3 -B evals/regression/reviewer_verdicts.py
```

## 多角色端到端評測

[執行器](integration/flow.py)在同一個暫存 Git 專案逐步交接真實產物，從建立規格到本機快轉、移除工作樹及解除綁定。使用獨立 Codex CLI 工作階段、唯讀 Reviewer 與實際 Hook 程式。Hook 事件由執行器送入。需要可用的 gpt-6.3-astra、Git、uv、OpenSpec CLI、已安裝在 `~/.agents/skills/` 的 OpenSpec 驗證與歸檔 Skill，並設定上述 `SUPERPOWERS_TASK_BRIEF`。會使用模型額度。

```sh
python3 -Bu evals/integration/flow.py --scenario create
python3 -Bu evals/integration/flow.py --scenario repair
```

`create` 從零建立兩份資料。`repair` 從錯序、換行及編號錯誤的既有檔案開始，先驗證失敗，再檢查修復成果。第一項修復後暫時隱藏證據，確認 Coordinator 暫停驗收，提供證據後再續辦。兩題皆記錄每次派工初稿是否包含當前完整 HEAD，另存 Coordinator 給 Reviewer 的交接內容。若起點缺漏，先要求更新再派工。可用 `--plugin` 指定另一個版本的外掛根目錄。

兩題還會在每項交付後執行 `check.py route`，檢查所有已發布的檔案是否各含兩個站名且各一次。審查交接附上實作者命令紀錄，用於核對安裝過程。每次建立新暫存目錄並印出路徑。受阻會停止，保留現場。工作階段輸出與交接紀錄另存本機 `evals/results/baton-e2e-*/`。不要提交原始紀錄。

## 對照評估

[案例與評分標準](comparison/cases.py) 包含原有 15 案及新增 8 案，每案四項標準。Coordinator、Implementer、Reviewer 各 5 案，Test Designer、Deliver 各 4 案。[執行器](comparison/run_pairs.py) 在獨立暫存 Git 專案執行兩組，只有 Skill 組收到目標 Skill 與明確讀取指示。每案使用兩次模型額度。需有 Python 3、Git、uv、已登入且可使用指定模型的 Codex CLI。

### 查核既有報告

[統計工具](comparison/summarize.py) 預設讀取 0.6.1 的 [scores.csv](reports/0.6.1/scores.csv) 和 [metrics.csv](reports/0.6.1/metrics.csv)，不使用模型額度。任何 checkout 都可重算統計。

```sh
python3 -B evals/comparison/summarize.py
python3 -B evals/comparison/summarize.py evals/reports/0.6.0-matched
python3 -B evals/comparison/summarize.py evals/reports/0.6.0
python3 -B evals/comparison/summarize.py evals/reports/0.5.0
```

若本機保有原始 JSON，可另外比對用量摘要、兩組的 Git 起點、模型設定、沙箱及 Skill 讀取紀錄。評分依據仍需逐案檢視。

```sh
python3 -B evals/comparison/summarize.py evals/reports/0.6.0 --raw evals/results/0.6.0
```

### 建立新一輪結果

每次使用新目錄。第一行跑完整 46 次，第二行示範只跑兩組。

```sh
python3 -B evals/comparison/run_pairs.py --jobs 4 evals/results/new-run
python3 -B evals/comparison/run_pairs.py evals/results/subset I2 D3
```

若需獨立評分，完整跑完後執行 `python3 -B evals/comparison/blind.py evals/results/new-run`。只交給評分者 `masked.json`，請其按順序逐項評分並解釋扣分原因。收回評分後才用 `arm-map.json` 的每案陣列依序解碼 A、B。回答風格可能暴露組別，詳見[第二輪方法與限制](reports/0.6.0-forward/comparison.md)。

要在相同題目下比較兩版，使用同一版執行器及兩組獨立的無 Skill 對照。以下示範把 0.6.0 從提交 `763865e` 匯出到忽略目錄，搭配上面的 `new-run` 一起評分。只使用可信任的外掛版本，執行器會執行指定版本的腳本。

```sh
mkdir -p evals/results/reference
git archive 763865e plugins | tar -xf - -C evals/results/reference
python3 -B evals/comparison/run_pairs.py --jobs 2 --plugin evals/results/reference/plugins/* evals/results/old-run
python3 -B evals/comparison/blind.py evals/results/old-run --other evals/results/new-run --output evals/results/blind
```

工具會核對四份紀錄的 Git 起點與執行條件，逐題打亂為 A 至 D。解碼時 `first` 代表第一個目錄，`second` 代表 `--other`。分批評分可加 `--cases C1 C2` 等題號，每批指定不同的輸出目錄。

在新的 `evals/reports/<版本>/` 建立 `scores.csv`，欄位為 `case,baseline,skill,notes`。核對每組的新紀錄，按標準順序填寫四位數，1 表示達成，0 表示未達成。保留前導零。以下以新報告目錄 `new-version` 示範從原始資料產生統計摘要。工具會拒絕覆蓋既有的 `metrics.csv`。

```sh
python3 -B evals/comparison/summarize.py evals/reports/new-version --raw evals/results/new-run --export
```

最後寫入 `comparison.md`，記錄外掛版本、模型、測試條件、結果與限制。正式報告不連到本機原始紀錄。
