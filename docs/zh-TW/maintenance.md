# 翻譯與打包

[繁中首頁](../../README.zh-TW.md) · [入門指南](getting-started.md) · [English](../en/maintenance.md)

## Skill 語言與打包

安裝時只載入 [英文版 SKILL.md](../../plugins/batoncue/skills)。[繁中翻譯](skills) 以 `SKILL.zh-TW.md` 保存，供維護時對照。譯文中的文件連結相對於譯文所在目錄，執行指令時的 Skill 路徑以已安裝的英文版為準。

新增、修改、刪除、移動或改名時，依 [AGENTS.md](../../AGENTS.md) 同步兩個版本。執行 `python3 -B tests/test_skill_sync.py` 檢查檔案配對、名稱及英文來源版本。翻譯並核對語意後，將檢查輸出的 `<!-- source-sha256: … -->` 放在對應繁中檔的最後一行。檢查不會自動翻譯或判斷語意。

在倉庫根目錄執行以下指令，通過同步檢查後，將目前工作區中已納入 Git 追蹤的 Marketplace 清單與 Plugin 檔案連同 LICENSE 打包。新增 Skill 時先將英文版加入 Git。解壓縮後可從解壓目錄依[入門指南](getting-started.md)安裝。

```sh
python3 -B tests/test_skill_sync.py &&
git ls-files .agents/plugins/marketplace.json plugins/batoncue | zip -q -X -@ - LICENSE > batoncue.zip
```
