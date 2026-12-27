# 任務切分與驗收情境

[繁中首頁](../../README.zh-TW.md) · [入門指南](getting-started.md) · [English](../en/acceptance.md)

## 驗收只靠兩份文件串接

`openspec/changes/<id>/test-scenarios.md` 定義此 Change 內唯一的 TS，`tasks.md` 引用 ID。詳見[任務計畫格式](skills/baton-coordinator/references/task-plan-format.zh-TW.md)。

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
