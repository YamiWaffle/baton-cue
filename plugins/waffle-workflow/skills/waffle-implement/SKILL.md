---
name: waffle-implement
description: 在 Waffle Coordinator 已核准並派發單一 Task 或審查修正時，由獨立 Implementer 製作、驗證並提交。
---

# 完成一項任務

1. 核對工作樹絕對路徑、目前分支、`git status --short`、任務邊界及引用的 TS。缺少有效情境就交回 Coordinator 補齊。保留其他人的修改，不變更計畫、核准狀態或工作樹配置。
2. 使用派工指定及適合此成果的專業工具。寫程式時使用 Superpowers test-driven-development，先執行測試確認因預期行為缺失而失敗，再做最小實作使其通過，重構後重跑。修錯先以回歸測試重現。非程式製作依參考與技術規格產出可直接檢視的成果。混合任務分別驗證。
3. 遇到非預期失敗或異常，使用 systematic-debugging 重現、找根因並驗證假設。遵守 Coordinator 剩餘修正次數，回報每次實際嘗試。涉及外部應用先確認實例和資產路徑屬於本次派工。
4. 自審差異與成果，依 verification-before-completion 實跑相關測試或檢視，保存必要預覽及結果。明列未驗項與原因，必要檢查未通過不得宣告完成。只暫存本次變更，檢查 `git diff --cached` 後提交，核對 `git rev-parse HEAD`。
5. 回報 Task、commit、逐項 TS 結果、實際指令或操作、證據位置及待整合項目。不得自行擴大範圍、推送、發布、合併或另行派工。
