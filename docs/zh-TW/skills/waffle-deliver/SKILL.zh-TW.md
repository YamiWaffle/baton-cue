---
name: waffle-deliver
description: 供 Waffle Flow Coordinator 在終審後執行或接續 Git 交付，含本機合併、PR/MR 與工作樹釋放。
---

# 交付

在目標功能工作樹先執行 `uv run --quiet "<本 Skill 目錄>/../../scripts/config.py" check --committed`（本 Skill 目錄取自此 SKILL.md 的絕對路徑）。無法執行或驗證失敗就停止並回報 Coordinator，不得自行補檔。每次接續交付或變更最終 SHA 後都要重驗。沿用 Coordinator 已核對的模式及遠端設定，缺少上下文或設定版本改變才重讀並核對授權。

依 verification-before-completion 核對工作樹、分支、基底、最終 SHA，以及終審、必要 TS、人工驗收、規格同步、歸檔差異與最終驗證證據。缺項、版本不符或有未處理變更時交回 Coordinator。

Owner 明示選項優先於專案 `.waffle-flow.toml`。Assisted（預設）逐項確認推送、開 PR/MR 和合併，已核准的操作不重問。Autonomous 和 Full-auto 在授權內自動執行。

## 依 `git remote -v` 選擇流程

**無遠端**　若基底已前進，先在功能分支整合基底、重驗與複審。依模式確認授權後，在乾淨且分支正確的基底工作樹執行 `git merge --ff-only <最終 SHA>`。衝突無法安全處理時保留現場。

**有遠端**　確認 remote 和基底，連線失敗不得改走本機合併。依已驗證的 `[remote]` 設定執行。先查遠端分支與 PR/MR，略過已完成的操作，必要步驟未啟用就回報。

1. 啟用 push 才執行 `git push -u <remote> HEAD:refs/heads/<功能分支>`。禁止強推或直推基底。
2. 用平台工具沿用來源與目標相同的 PR/MR，或依 request 建立 draft、ready（off 不建立），附摘要與驗證證據。Draft 轉 Ready 需明確授權。
3. 核對 head 與核准 SHA，確認必要 Review、CI、驗收及平台規則。需修正交回 Coordinator 派工、重測、複審並更新原請求。只有啟用 merge、已授權且全數通過才按專案策略合併，使用平台提供的 head SHA 條件。等待期間保留工作樹並回報連結與狀態。
4. 確認 PR/MR 已合併至正確基底，從平台取得整合提交（含 squash 或 rebase），執行 fetch。

## 確認整合後釋放

以 `git merge-base --is-ancestor <整合提交> <目標基底>` 驗證。本機快轉用最終 SHA，遠端用更新後的遠端追蹤分支。遠端交付且啟用 sync_base 時，確認本機基底分支正確且工作樹乾淨後只快轉同步。

從功能工作樹外核對歸屬、路徑、分支、SHA，確認乾淨且無未保存資產。執行 `git worktree remove <功能工作樹>` 並重新列出確認，禁止強制移除。回報交付階段、提交、PR/MR、同步和釋放結果，由 Coordinator 決定是否接續。

<!-- source-sha256: fbb1e68316605a89cebbddd4fc8c3b6803fd53673b18739d92e62c1c8a36db05 -->
