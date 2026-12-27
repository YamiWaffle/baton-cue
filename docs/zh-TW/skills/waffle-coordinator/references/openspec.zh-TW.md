# OpenSpec 產物流程

- 執行 `openspec list --json`。新變更另執行 `openspec instructions create --json` 並套用專案背景。寫入前確認 `root.path` 解析後指向此工作樹。根目錄缺失或不相容、CLI 錯誤、lifecycle 錯誤或 ID 衝突時，停止並回報。不得隱式初始化。既有變更先讀檔案與狀態，略過建立步驟。
- 新變更先處理一次 `lifecycle.before`，依設定的 schema 執行 `openspec new change <id>`（僅在明確指定時加上 `--schema <name>`），成功後在撰寫產物前處理一次 `lifecycle.completed`。若有 `lifecycle.handling` 就依其規定辦理。全程遵守暫停要求與授權範圍。失敗時保留進度並回報。
- 建立後或續辦時，以及每份產物寫完後執行 `openspec status --change <id> --json`。確認 `changeRoot` 符合本工作樹內未經符號連結的 `openspec/changes/<id>`。依 `requires` 的相依順序處理所有 schema 產物，即使 `applyRequires` 已顯示完成，也要檢查所有間接相依產物。
- 每份產物寫入前執行 `openspec instructions <artifact-id> --change <id> --json`。從磁碟重讀相依產物並檢視相關專案檔案。在 `context` 與 `rules` 約束下遵循 `instruction` 和 `template`。只寫入符合 `resolvedOutputPath` 且解析後位於該變更內的路徑。不得建立標記為略過的產物。派工 Hook 要求列出的每份產物均為 `done` 且檔案非空。若 schema、路徑或授權限制不相容，停止並回報。
