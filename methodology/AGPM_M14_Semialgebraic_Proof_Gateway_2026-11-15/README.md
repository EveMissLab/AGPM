# AGPM–M14｜半代數幾何與非線性來源保真證書

**研究主線**：AGPM M0～M14，不與 RH–AGPM R20、BSD × RH–AGPM、Moser W3 分支混合。

**新增功能**：在有限、規範有理資料下，核驗 `GLOBAL_INCLUDED`、`GLOBAL_DISJOINT`、`SOURCE_WITNESS`、`INCLUSION_COUNTEREXAMPLE` 四種跨非線性幾何證書。使用精確稀疏有理多項式、SOS 正性及含源約束乘積的預序恆等式。生成器是不受信任的；獨立 Checker 不匯入生成器。

### 載入前提

- 上游 AGPM–M13：`13e8dbbe6e1483a26d220d7ed5fcb748988b4c67`（自 M12 派生）。
- 唯一新增檔案位於 `M14_DELTA_ONLY/`。不含任何 M0～M13 檔案的覆蓋版本，不自動 Git commit 或 push。
- 支援 Python 3.10+，只依賴標準函式庫；目標 Windows 3.14.5 的本地驗收由使用者代理執行。

### 本包驗收

```powershell
powershell -ExecutionPolicy Bypass -File .\M14_DELTA_ONLY\scripts\run_local_validation.ps1
```

### 與原 AGPM 工作樹接入驗收

請先在獨立 `git worktree` 由 M13 建立新本地分支，勿變更正在進行的 Moser W3 工作樹。由本包解壓根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M14_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "D:\path\to\AGPM-M14-worktree"
```

- `M14_DELTA_ONLY/paper/`：完整繁體中文正式 Markdown 原稿。
- `M14_DELTA_ONLY/docs/`：可執行契約、幾何域接入路線。
- `M14_DELTA_ONLY/src/agpm_m14/`：候選產生器、精確多項式工具、**獨立**驗證器。
- `M14_DELTA_ONLY/fixtures/`：12 份來源與證書對照樣本。
- `M14_DELTA_ONLY/tests/`：205 項標準庫單元／對抗測試。
- `M14_DELTA_ONLY/references/`：M13 來源 SHA-256 釘選與分支先決條件。
- `M14_DELTA_ONLY/evidence/`：預驗收收據、原始測試摘要及參照證書索引。
- `SHA256_MANIFEST.json`、`verify_release.py`：發行完整性。

**明確限制**：沒有非線性可滿足性通用搜尋器、沒有完整 CAD 或 Lean／Coq 機械定理驗證；不能以 M14 結果宣布 RH、GRH、BSD 或全部幾何問題已證明。某項證書未被接受，不代表原命題一定為假。
