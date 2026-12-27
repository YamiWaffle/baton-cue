---
name: waffle-deliver
description: 由 Waffle Coordinator 在 Feature 終審後執行本機合併或遠端推送、PR/MR、CI、合併和工作樹釋放。也用於接續待合併的 Waffle 交付。
---

# 交付一個已驗收版本

先確認授權、模式、工作樹、基底、分支及最終 SHA。核對終審、必要 TS、人工驗收、規格同步與歸檔、歸檔差異檢查及最終驗證證據。缺項、版本漂移或工作樹有未處理變更就先交回協調步驟。遵循 verification-before-completion，留下實際結果。

讀取專案 `.waffle-workflow.toml`，本次 Owner 明示選項優先。預設 assisted。Assisted 在推送、開 PR/MR、合併前逐項確認，已明確核准的同一操作不重問。Autonomous 和 Full-auto 只在既有授權內自動執行。

## 依 git remote -v 選路徑

**無遠端**　Assisted 等合併確認，另外兩種模式驗收通過後自動合併。在乾淨且已檢出正確基底分支的工作樹確認基底未漂移，再執行 `git merge --ff-only <最終 SHA>`。基底已前進時，先於功能分支按專案慣例整合基底、重驗與複審。遇到無法安全處理的衝突就保留現場。

**有遠端**　確認目標 remote 及 base，無法連線不能改走本機合併。讀取 `[remote]` 的 `push = false`、`request = "off"`（off、draft、ready）、`merge = false`、`sync_base = true` 作為缺省值。

1. 先查現有遠端分支與 PR/MR，已完成的操作不重做。需要推送且已啟用時，以 `git push -u <remote> HEAD:refs/heads/<功能分支>` 推送，禁止強推。未啟用必要步驟時回報缺口，不自行提高權限。
2. 依 request 用平台原生工具建立或復用相同來源和目標的 PR/MR，附變更摘要與驗證證據。off 不建立。Draft 轉 Ready 需明確授權。未開 PR/MR 不直接推送基底。
3. 確認最新 head 與核准 SHA 一致，檢查必要 Review、CI、驗收和平台規則。需修正就交回 Coordinator 派工、重測、複審並更新原請求。等待審查、CI 或人工合併時保留工作樹，回報連結及狀態。只有啟用 merge、已授權且全部通過時才按專案策略合併，使用平台提供的 head SHA 條件避免合錯版本。
4. 查明 PR/MR 已合併至正確基底，取得整合提交，fetch 後核對遠端基底包含該提交。Squash 或 rebase 使用平台回報的整合結果。若 sync_base 開啟，確認本機基底工作樹乾淨且分支正確後只快轉同步。

## 收尾

用 `git merge-base --is-ancestor <整合提交> <目標基底>` 確認整合。本機快轉使用最終 SHA。僅推送、開請求或排入合併佇列都不算已整合。從工作樹外再次核對歸屬、路徑、分支、SHA、乾淨狀態及未保存資產。執行 `git worktree remove <功能工作樹>` 並重新列出確認，不強制移除。回報交付階段、提交、PR/MR、同步與釋放結果，交回 Coordinator 判斷是否接續。
