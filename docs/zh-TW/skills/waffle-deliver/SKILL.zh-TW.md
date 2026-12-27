---
name: waffle-deliver
description: 供 Waffle Flow Coordinator 在終審後執行或接續 Git 交付，含本機合併、PR/MR 與工作樹釋放。
---

# 交付

在目標功能工作樹先執行 `uv run --quiet "<本 Skill 目錄>/../../scripts/config.py" check --committed`（本 Skill 目錄取自此 SKILL.md 的絕對路徑）。無法執行或驗證失敗就停止並回報 Coordinator，不得自行補檔。每次接續交付或 HEAD 變更後都要重驗。沿用 Coordinator 已核對的模式及遠端設定，缺少上下文或設定版本改變才重讀並核對授權。

依 verification-before-completion 在兩階段都核對工作樹、分支、基底，以及內部終審、必要 TS、人工驗收與驗證證據。確認功能分支 HEAD 符合 Coordinator 確認的候選 SHA。若受審 SHA 不同，須有 Coordinator 說明終審結果為何仍適用於此候選版本。初次交付要求 change 為 active，禁止合併。最終整合另須核對 Coordinator 的獨立歸檔提交 SHA、規格同步與歸檔差異，以及最終 SHA 的驗證證據。

缺少證據、版本不符、有未處理變更、CI 失敗或收到修改要求時暫停。保留工作樹，向 Coordinator 回報階段、候選 SHA、阻礙、恢復條件與已有的請求連結。沿用原分支及原 PR/MR。若有待簽核項目，明列簽核須涵蓋的 SHA。等待期間若 HEAD 改變，先重新確認候選版本，核對每項核准是否仍適用，失效的簽核須重新取得。

歸檔、revert、派工修正、重測與複審均由 Coordinator 負責。歸檔後若需修正或整合基底，交回歸檔 SHA 並指出 lifecycle 重播風險。依[交付期間的修正](../waffle-coordinator/references/delivery.zh-TW.md#交付期間的修正)，Coordinator 在 revert 前須確認歸檔範圍及外部副作用能否安全重播。不確定時停止。

Owner 明示選項優先於專案 `.waffle-flow.toml`。Assisted（預設）逐項確認推送、開 PR/MR 和合併，已核准的操作不重問。Autonomous 和 Full-auto 在授權內自動執行。

## 依 `git remote -v` 選擇流程

**無遠端**　任一階段若需整合基底，交回 Coordinator 整合、重驗並複審。就緒後將 active change 交回歸檔。最終檢查通過且依模式取得授權後，才重新核對基底與功能分支 HEAD 均符合已確認的版本，在乾淨且分支正確的基底工作樹執行 `git merge --ff-only <最終 SHA>`。發生衝突時保留現場。

**有遠端**　確認 remote 和基底，連線失敗不得改走本機合併。依已驗證的 `[remote]` 設定執行。先查遠端分支與 PR/MR，略過已完成的操作，必要步驟未啟用就回報。

1. 啟用 push 才執行 `git push -u <remote> HEAD:refs/heads/<功能分支>`。禁止強推或直推基底。
2. 用平台工具沿用來源與目標相同的 PR/MR，或依 request 建立 draft、ready（off 不建立），附摘要與驗證證據。Draft 轉 Ready 需明確授權。
3. 兩階段都須核對請求的 head 與已確認的候選 SHA 一致，確認必要審查、CI、驗收及平台規則。初次檢查通過後將該 SHA 交回 Coordinator 歸檔。接續時推送歸檔提交至原請求並更新證據。針對最終 head 重查所有條件，包含已失效的核准。只有啟用 merge、已授權且最終檢查全數通過才按專案策略合併，以已確認的候選 SHA 作為平台的 head SHA 合併條件。
4. 確認 PR/MR 已合併至正確基底，從平台取得整合提交（含 squash 或 rebase），執行 fetch。

## 確認整合後釋放

以 `git merge-base --is-ancestor <整合提交> <目標基底>` 驗證。本機快轉用最終 SHA，遠端用更新後的遠端追蹤分支。遠端交付且啟用 sync_base 時，確認本機基底分支正確且工作樹乾淨後只快轉同步。

從功能工作樹外核對歸屬、路徑、分支、SHA，確認乾淨且無未保存資產。執行 `git worktree remove <功能工作樹>` 並重新列出確認，禁止強制移除。回報交付階段、提交、PR/MR、同步和釋放結果，由 Coordinator 決定是否接續。

<!-- source-sha256: 84686ca6106543f93404ad82402b0ebd3cec1231470cf72c5acb0ffc4d1ecfe3 -->
