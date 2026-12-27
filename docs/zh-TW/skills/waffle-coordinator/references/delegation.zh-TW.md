# 派工程序

## 每次派工

- 用宿主原生工具依 Superpowers subagent-driven-development 逐項派工，每次使用全新上下文（支援時 `fork_turns="none"`）。禁止巢狀派工。缺少必要隔離或權限控制時，停止並回報。
- 除了任務內容，只傳該角色的有效設定與必要限制。不附整份 TOML，不要求子代理重讀或重驗。啟動時依宿主能力套用設定，核對可見的角色、模型與推理強度。只回報差異，明確不符就停止該派工。

## Test Designer

委派情境設計時使用 Coordinator 設定，提供 waffle-test-designer 工作樹與 Change 路徑、需求及驗收參考。Coordinator 直接使用此技能時無須派工。

## Implementer

1. 選用 Skill、Plugin、MCP 與驗證工具。跨任務協調目標應用、專案、資產、快取及隔離安排。無法隔離時排隊獨占。
2. 檢查工作樹及 Git 讀取權限、工具權限及證據保存能力。除非核准任務明定不變更版本庫且免提交，否則另須確認能在目標工作樹暫存及提交。缺少必要權限時停止並回報。
3. 在功能工作樹重新產生 Superpowers 任務摘要。將下例中的 Change ID 與任務標題完整編號換成實際值，不得使用 CLI 清單序號。

   ```sh
   bash "<absolute-path-to-subagent-driven-development>/scripts/task-brief" "openspec/changes/<id>/tasks.md" 1.1
   ```

   派工前檢查摘要，確認只包含目標任務與共用背景（含群組目錄）。若擷取失敗或內容有誤，先修正計畫並重新擷取。修訂後捨棄舊摘要，重新檢查新摘要。
4. 使用 `agent_type="waffle-implementer"`，每次使用唯一的 `task_name`，開頭為 OpenSpec change ID（將連字號換成底線）加上 `__`，例如 `add_login__task1`。提供摘要檔路徑、工作樹絕對路徑、分支、核准範圍、任務、規格、TS、工具與驗證指令。一併提供提交要求、相關資源目標、隔離安排及剩餘修正次數。
5. 若 Hook 拒絕派工，先解決回報的計畫或綁定問題再重試。不得改用其他角色或重新初始化來繞過 Hook。

## Reviewer

每次審查含重試均派一位全新的 waffle-reviewer。以一次任務審查取代 Superpowers 的兩次獨立審查派工。宿主須強制唯讀，否則停止並回報。提供階段、工作樹、Change 路徑及範圍內的原始需求、規格、TS 與驗收參考。允許獨立唯讀查閱簡報以外的必要資料。複審時附上前次發現、阻礙、修訂內容與相關證據。

- **規劃審查** — 指明完整計畫與預定檢查。
- **任務審查** — 提供完整任務 ID、核准範圍、必要相依成果、原始起始與受審 SHA、Implementer 報告及逐項 TS 的受驗版本與證據內文或可存取位置。免提交任務須附核准依據及驗證前後狀態。要求同一位 Reviewer 分別判定規格符合性與實作品質。
- **最終審查** — 附上基底與受審 SHA、全部任務驗收紀錄、逐項 TS 的受驗版本與證據、整合結果及 OpenSpec Verify。
