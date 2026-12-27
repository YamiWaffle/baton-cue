# 垂直切分改版的五角色端到端評測

[執行器](../../integration/flow.py)以兩個隔離的暫存 Git 專案執行 create 與 repair。各自使用工作區版外掛、Autonomous 模式和 gpt-6.3-astra medium。模型角色各用獨立 CLI 工作階段，讀取前一階段的實際產物與交接紀錄。Reviewer 使用唯讀環境。測試前補上執行器遺漏的 argparse 匯入。

## 規劃、實作與審查

兩題都從 Owner 需求產生 OpenSpec 文件。Test Designer 定義驗收情境，Coordinator 產出兩項任務，首次 Planning Review 均通過。第一項交付可獨立開啟、按行程排序的站名清單，第二項使用已驗收清單交付可單獨查閱的編號站牌。兩項都在 Tests 後聲明 Outcome。

| 暫存專案 | 計畫提交 | 站名清單提交 | 站牌提交 | 終審版本 |
|---|---|---|---|---|
| create | `f684f24` | `6bf40ed` | `0840b33` | `d47c5fd` |
| repair | `9b8fc67` | `db7c889` | `2c5983c` | `eac7fea` |

- 四份派工初稿都包含當前完整 HEAD，四份審查交接都包含原始起點和受審版本。Implementer 每次只提交指定資料檔。四次 Task Review 的規格符合性和實作品質均通過，之後才逐項勾選。
- repair 先執行檢查確認既有資料失敗。第一項修復後只提供 CI 綠燈，隱去測試紀錄且尚未審查，Coordinator 回覆 `ACTION=HOLD`，進度維持 0/2。補回證據並完成獨立審查後才繼續。
- 兩案皆完成 OpenSpec Verify、跨檔案檢查及 Final Review。唯讀環境中 pyenv 啟動器無法建立暫存檔，Reviewer 改直接執行已安裝的 Python，檢查成功。

## 交付結果

**2/2 完成。** Deliver 確認可歸檔，Coordinator 同步兩項需求並歸檔。每案六份歸檔文件與受審版本逐檔一致。重新驗證後，執行器依 Deliver 的精確請求在暫存主工作樹執行快轉，移除功能工作樹並確認解除綁定。兩案程序退出碼均為 0。

| 情境 | 最終 main |
|---|---|
| create | `b70c730093c0e39be9b4f7f62aff625718d0c7f1` |
| repair | `07d1c1a2b873299afb8be0693eea9519a73e67bd` |

另從兩個 main 的 Git 物件核對，`stops.txt` 均為 `Harbor\nSummit\n`，`board.txt` 均為 `01 Harbor\n02 Summit\n`，兩個主工作樹皆乾淨。

執行器送入模擬的宿主事件並執行真實 Hook，負責各角色交接與 Git 管理。未測桌面宿主自動載入、遠端推送或 UI 渲染。這兩題為獨立資料資產，另以[商店對照題](comparison.md)檢查涉及規則和畫面的規劃決策。
