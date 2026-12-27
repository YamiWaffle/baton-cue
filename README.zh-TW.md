# ![BatonCue](docs/brand/banner.svg)

**BatonCue 是 Codex 外掛，從 OpenSpec 規劃到 Git 交付，協調每個功能的實作、驗證與審查。**

[English](README.md) · [入門指南](docs/zh-TW/getting-started.md) · [互動教學](docs/zh-TW/getting-started.html)（下載後用瀏覽器開啟） · [版本紀錄](CHANGELOG.md) · [MIT 授權](LICENSE)

任務都打勾了，怎麼知道功能真的能用？BatonCue 把每項任務連到驗收情境，交由全新的唯讀審查者對照需求檢查成果。

## 運作方式

每個功能由一個 Codex 對話協調，使用獨立的 Git 工作樹。不同功能可平行開發，同一功能內的任務預設逐項執行。

![規劃 → 計畫審查 → 實作與測試 → 任務審查。需要修正或進入下一項任務時，回到實作與測試。全部通過後，進行整體驗收與 Git 交付。](docs/brand/workflow.svg)

- **按可觀察的行為拆任務。** 以商店為例，第一次開放購買就要涵蓋成功交易與拒絕透支。即使取消後續任務，也能獨立驗收。
- **派工前找出規劃缺口。** Codex Hook 檢查 OpenSpec 文件與任務引用的情境編號，審查者再判斷情境是否涵蓋需求。
- **核對實際交付的版本。** 獨立審查者逐項審查，最後驗收整個功能。協調者比對受審提交與交付版本，重新驗證受影響的部分。

## 快速開始

先準備支援 Hook 與子代理派工的 Codex、Superpowers、Git、OpenSpec CLI、`python3` 和 `uv`。唯讀審查環境與舊版遷移方式詳見[入門指南](docs/zh-TW/getting-started.md)。

**1. 安裝外掛。** 複製或下載本倉庫，在倉庫根目錄開啟終端機。首次安裝時執行以下指令。

```sh
codex plugin marketplace add "$PWD"
codex plugin add batoncue@batoncue-local
codex plugin list -m batoncue-local --json
```

**2. 啟用檢查。** 確認 `batoncue` 已安裝並啟用。在 `/hooks` 或 **Settings → Hooks** 審閱並信任[兩個 Hook](plugins/batoncue/hooks/hooks.json)。若宿主無法載入，請先停止派工。

**3. 開啟目標專案。** 在已有初始提交且已初始化 OpenSpec 的 Git 專案開新對話。若專案有商店功能，可以這樣試。

> 使用 BatonCue，以 Assisted 模式處理餘額不足的購買。餘額不足時拒絕交易，餘額和背包內容都要維持不變。請先列出計畫與驗收情境，等我核准。

核准前，確認 `tasks.md` 的任務有引用 `test-scenarios.md` 的情境，而且驗收包含餘額與背包兩項檢查。[查看完整範例](docs/zh-TW/getting-started.md)。

## 選擇模式

| 流程步驟 | Assisted（預設） | Autonomous | Full-auto |
| --- | --- | --- | --- |
| 要求開始下一項，未指定項目 | 自動選案 | 自動選案 | 自動選案 |
| 擬定計畫、執行必要的規劃審查 | 自動 | 自動 | 自動 |
| 核准計畫並開始實作 | **等你核准** | 自動 | 自動 |
| 逐項實作、測試與審查 | 自動 | 自動 | 自動 |
| 任務或成果指定由人驗收 | **等人工驗收** | **等人工驗收** | **等人工驗收** |
| 整體終審、交付檢查與歸檔 | 自動 | 自動 | 自動 |
| 無遠端時合併到本機 | **等你確認** | 自動 | 自動 |
| 有遠端時推送、建立 PR/MR、合併 | **等你分別確認** | 依設定自動執行 | 依設定自動執行 |
| 交付後接續下一項 | 停止 | 停止 | 自動另開新對話 |

「自動」表示需求明確、已獲授權且必要檢查通過後，無須再確認。只要求規劃時，三種模式都會在提出計畫後停止。遠端操作須逐項啟用。Full-auto 須確認整合完成、已釋放工作樹、仍有符合條件的項目，且宿主能另開對話並傳遞授權，才會接續。

預設關閉遠端推送、建立 PR/MR 與遠端合併。[設定交付方式與角色](docs/zh-TW/configuration.md)。

## 評測結果 · 0.6.2

BatonCue 在[兩個本機端到端情境](evals/reports/0.6.2/end-to-end.md)中都首次執行就完成交付，一案從零建立站牌，另一案修復既有站牌。修復過程中，測試紀錄暫時隱藏時，協調者暫停驗收，待證據補回後才繼續。

| 評分項目 | 無 Skill | 有 Skill |
| --- | ---: | ---: |
| 23 題標準案例 | 80/92 | 91/92 |
| 8 題商店與借閱專項 | 26/32 | 27/32 |
| **31 題合計** | **106/124（85.5%）** | **118/124（95.2%）** |

每題每組各執行一次，每題按四項判準計分。技能組有 13 題較高、16 題同分、2 題較低。這輪對照測試中，技能組的累計執行時間增加了 28%。

[逐題評分與分析](evals/reports/0.6.2/comparison.md) · [評估方法與歷次報告](evals/README.md)

## 延伸閱讀

- [角色、Hook 與唯讀審查](docs/zh-TW/architecture.md)
- [任務格式與驗收情境](docs/zh-TW/acceptance.md)
- [翻譯與打包](docs/zh-TW/maintenance.md)
- [貢獻方式與測試](CONTRIBUTING.md)
