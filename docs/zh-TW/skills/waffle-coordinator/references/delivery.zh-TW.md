# 交付流程

記錄通過終審的完整 SHA。每次交給 Deliver 前，將它與候選版本 HEAD 比對。若不同，檢視從受審 SHA 到 HEAD 的完整差異。只有成果、驗收條件和驗收證據都不受影響時，才可沿用終審結果。若有影響，重驗受影響的項目並複審。無法判斷影響時就停止。交給 Deliver 時提供受審與候選版本的 SHA，跨版本沿用終審結果時說明理由。

1. **送審。** 驗收與內部複審通過後，提交規劃與進度，保持 change 為 active。依 verification-before-completion 在此 SHA 驗證，執行 [waffle-deliver](../../waffle-deliver/SKILL.zh-TW.md) 初次交付。若需整合基底，在功能分支整合、重驗並複審後再送審。
2. **合併前歸檔。** 等 Deliver 確認此 SHA 的初次 CI、必要審查及驗收均通過，無遠端時則確認本機整合條件已滿足。確認 HEAD 仍符合該 SHA 且工作樹乾淨。用 openspec-archive-change 同步規格並歸檔。檢查差異，只將本次 change 的規格同步與歸檔合為一筆獨立提交，記錄其 SHA。在最終 SHA 重跑相關檢查，再接續 Deliver，於原 PR/MR 或本機分支完成整合。

## 交付期間的修正

- 歸檔後若需修正或整合基底，先確認尚未整合，原 Session、工作樹、分支、基底 SHA 與 change ID 均相符，且工作樹乾淨。確認記錄的歸檔提交位於此分支且僅包含預期的規格同步與歸檔。撤銷或重複執行操作前，先核對 lifecycle 副作用。Git 無法撤銷外部副作用。
  上述檢查通過後才執行 `git revert <archive-commit-sha>`，不得改寫歷史。確認主規格與原 active change 已還原。派工前重查 OpenSpec status、changeRoot、產物、任務與 TS。若有疑慮、無法安全重跑 lifecycle、發生衝突或還原失敗，保留進度、停止並回報。不得重新初始化來繞過 Hook。
- 初次送審或 revert 後的修正都須保留原始需求、驗收參考與 TS ID。在同一份計畫重開受影響任務或新增修正任務，視需要增加回歸情境，重查對應與範圍授權。重新產生任務摘要，依原流程通過派工關卡、重測、執行 openspec-verify-change 並由唯讀 Reviewer 複審。跨交付嘗試沿用同一根因的剩餘修正次數。回到原分支與原 PR/MR 的初次交付流程，通過後再歸檔。
