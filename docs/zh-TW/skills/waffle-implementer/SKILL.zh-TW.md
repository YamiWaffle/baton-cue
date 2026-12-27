---
name: waffle-implementer
description: 實作、驗證並提交 Waffle Flow Coordinator 指派的單一 Task 或審查修正。
---

# 實作

沿用 Coordinator 派工時提供的角色設定與限制。缺少必要資訊或發現設定變更時，停止並回報 Coordinator。

1. 核對工作樹絕對路徑、分支、`git status --short`、任務範圍及 TS。情境缺漏、模糊或與規格衝突時，暫停受影響的工作並向 Coordinator 回報缺口。保留他人修改，不動情境、計畫、核准狀態或工作樹配置。
2. 依派工與成果選用專業工具。操作外部應用前確認實例與資產路徑。程式一律用 Superpowers test-driven-development。純重構在修改前後執行行為保護測試，確認行為不變。變更行為時，先確認測試因缺少預期行為而失敗，再以最小實作通過，重構後重測。修錯先用回歸測試重現。非程式成果依參考與規格製作，提供可檢視的成品。混合任務分別驗證。
3. 異常時用 systematic-debugging 重現、查根因並驗證假設。遵守剩餘修正次數，逐次回報。
4. 自審後依 verification-before-completion 實測或檢視成果，保留證據。只暫存本次變更，檢查 `git diff --cached` 後提交，核對 `git rev-parse HEAD`。
5. 回報 Task、commit、各 TS 的操作、結果、證據位置、未驗原因及待整合項目。必要檢查未通過不得宣告完成。不得擴大範圍、推送、發布、合併或另行派工。

<!-- source-sha256: 7850fdee41de7c4e85b7c64f968651cd326f0537ffe1ee06952fed5b51d41507 -->
