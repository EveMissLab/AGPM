# AGPM–M23｜多維半代數投影、證書拼接與全域幾何回譯

版本：2026-11-16 v1.0。**只新增 M23 獨立研究封包，不修改歷史程式、Moser、RH、BSD 或 `main`。**

本輪受限於二／三維**有界有理閉盒基底**，加一條有界半開實數纖維；每個纖維約束對纖維變數最高一次，對基底變數具有理二次多項式係數。這是三／四維來源的半代數**單纖維**消元，不是通用 CAD 或完整多變數量詞消去。

核心模式：`PROJECT`（逐點等價）、`GLOBAL_INCLUDED`、`GLOBAL_DISJOINT`（有限全覆蓋閉盒上的全稱結論）、`UNIFORM_WITNESS`、`SOURCE_WITNESS`。全域證書使用精確張量 Bernstein 界；未知保留 UNKNOWN。

## 交付內容

- `M23_DELTA_ONLY/paper/`：完整 UTF-8 Markdown canonical 原稿。
- `M23_DELTA_ONLY/src/agpm_m23/`：標準函式庫稀疏有理多項式、未可信 producer、獨立 Checker。
- `M23_DELTA_ONLY/fixtures/`：34 份固定來源。
- `M23_DELTA_ONLY/evidence/`：30 份正式證書、4 份 UNKNOWN 登記、測試及否證來源。
- `M23_DELTA_ONLY/scripts/`：獨立證書、決定性、壓力、父版本、Windows 全量驗收。
- `M23_DELTA_ONLY/references/`：M22 已修補提交及 11 份來源位元組釘選。
- `SHA256_MANIFEST.json` 和 `verify_release.py`：跨平台 POSIX 路徑排序，發行檔逐位元組驗證。

## 本地預驗收

```powershell
powershell -ExecutionPolicy Bypass -File .\M23_DELTA_ONLY\scripts\run_local_validation.ps1
```

## Windows Python 3.14.5 歷史全量驗收

使用獨立 worktree，從 M22 `a7f959297973b8638e5ee7103ab8c5cf80b42b4d` 派生，勿覆寫 M22 原目錄。

```powershell
git -C "<WORKSPACE>\AGPM" worktree add -b feat/agpm-m23-multidimensional-geometric-gluing "<WORKSPACE>\AGPM-M23" a7f959297973b8638e5ee7103ab8c5cf80b42b4d
```

解壓 ZIP 到另一資料夾並在封包根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M23_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M23" -FullHistory
```

此腳本先執行 M23 的 261 項新測試，再由上游 M22 的原始一鍵腳本重播 M0～M22 的 2,594 項舊測試，**預期合計 2,855 項**，另有獨立證書與 SHA-256 核對，不重複計作 unittest。

M22 原版 `check_independent.py` 及 `verify_release.py` 已於本輪模型容器針對原封包重新通過；新 M23 的 Windows 與全量回歸尚待使用者本地端執行。來源文件不應宣告 Lean／Coq 已完成。

**研究狀態：** RH=false、GRH=false、BSD=false、LEAN=false、GENERAL_CAD=false、COMPLETE_MULTIVARIATE_QE=false。
