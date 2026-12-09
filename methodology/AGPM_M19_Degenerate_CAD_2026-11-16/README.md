# AGPM–M19｜共同因子分層、零化截面與退化 CAD 證書

**日期：** 2026-11-16 · **父基準：** AGPM M18 Git commit `9c428d4c0c105c6987249c711b0d3b6c851d116c`

本封包為 M18 的**純新增**研究增量：完整 UTF-8 學術原稿、Python 標準庫的二次纖維退化投影器、從來源重算的獨立 Checker、69 個完整固定來源證書、M18 原 38 份成功與 3 份 UNKNOWN 橋接、171 項單元／對抗測試、確定性壓力與篡改拒絕、M18 原始位元組／SHA-256、Windows Python 3.14.5 全量驗收腳本與發行完整性收據。

## 主要成果

- M18 41 份原始來源在新方法下全部認證，包括原三份 `UNKNOWN`；原 M18 成功 38 份使用未修改 Checker 全部重驗，真值一致。
- 28 份全新退化來源：泛型重根、隨 x 變動比例的重合曲線、二次式共同線性因子、次結果式關鍵點、無理代數截面整條零化、開閉邊界與真假反例。
- 69 份證書、149 個（逐來源）基底臨界代數根、1,679 個二維符號胞、23 份重複判別式恆等式、24 份共同因子／比例證書。確定性 45 題壓力來源與 5,445 個有理格點只作反例搜尋。
- **非**一般 CAD、非三維或更高次多項式完備量詞消去、非 Lean/Coq 形式化、更非 RH／GRH／BSD 證明。

## 本地預驗收（不需要網路）

在解壓出的封包根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M19_DELTA_ONLY\scripts\run_local_validation.ps1
```

這只能核對自含封包，不能宣稱重跑了 GitHub 上的 M0～M18 原始資料。

## Windows 完整上游驗收

建議由已驗收 M18 SHA `9c428d4` 建立新隔離 worktree；詳細命令見 `M19_DELTA_ONLY/docs/WINDOWS_LOCAL_ACCEPTANCE.md`。

```powershell
powershell -ExecutionPolicy Bypass -File .\M19_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M19" -FullHistory
```

腳本只讀不寫 Git，不會自動 push、merge、或覆蓋歷史證據。推薦分支 `feat/agpm-m19-degenerate-quadratic-cad`。

## 檔案說明

- `M19_DELTA_ONLY/paper/`：完整學術原稿。
- `M19_DELTA_ONLY/src/agpm_m19/`：新增演算及獨立 Checker。
- `M19_DELTA_ONLY/src/agpm_m18/`：M18 當時的**原位元組**只讀低層依賴（由 SHA256 pin 核查）。
- `M19_DELTA_ONLY/evidence/`：真實生成的完整來源證書、確定性與壓力檢查收據。
- `M19_DELTA_ONLY/fixtures/`：M18 41 個未修改來源，以及 M19 新增 28 個來源。
- `M19_DELTA_ONLY/references/`：M18 原始收據／UNKNOWN 及來源釘選。
- `M19_DELTA_ONLY/scripts/`、`tests/`：重播、獨立核查、來源比對、Windows 腳本及篡改測試。

正式原稿與所有 JSON 以 UTF-8 without BOM + LF 保存。證書驗收中原始 SHA-256 只保證位元組完整性，不能代替數學證明或簽章。
