# AGPM × Moser W5 — 凸多邊形與連續旋轉區間證書

**日期：** 2026-11-15。W5 是以 GitHub `kakon77777-commits/AGPM` 的 W4 分支提交 `1223e80` 為父版本設計的 **add-only delta**，不得覆蓋 AGPM M0–M12、W0–W4、RH 分支及任何本地未追蹤檔案。

## 安裝

建議先在 AGPM 根目錄確認 W4 工作樹乾淨、目前父提交為 `1223e80`，然後建立本地分支 `feat/agpm-moser-w5-convex-cayley-intervals`。不要合併到 `main`、不要更動其他分支。

從 W5 ZIP **解壓目錄**執行以下命令（第一行僅預檢，第二行只新增檔案）：

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

Windows 原生整合驗收：

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w5_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

安裝器只新增 manifest 中 13 個檔案，不會呼叫 Git、CI、網路、GitHub API；再次執行 `--apply` 會拒絕覆寫。安裝完產生的 `evidence/AGPM_MOSER_W5_REFERENCE_REPLAY.json` **不在增量封包內**，需由本地原始程式生成與驗證後自行決定是否納入 commit。

## 數學核心

- `docs/agpm/AGPM_MOSER_W5_FORMAL_SOURCE_2026-11-15.md`：正式 UTF-8 數學原稿，唯一 LaTeX source delimiters 為 `$`／`$$`，嚴格驗證後寫入。
- `moser_w5_core.py`：任意嚴格凸有理多邊形、Cayley 半角連續胞、精確區間運算、固定平移。
- `moser_w5_prover.py`：有限網格字典逐路徑搜尋、AGPM-M1 代表頂點、區間半平面餘量。
- `moser_w5_checker.py`：不匯入 W5 producer/core，獨立重算字典、旋轉包絡、半平面不等式、AGPM-M1 收據及群政策。
- `examples/agpm_moser_w5_angle_cells.json`：四組正反測試；包括 1,089 條路徑完整八邊形、40 條截斷、較窄八邊形角度目錄不足，以及全反射的 E(2) 八邊形。
- `tests/test_moser_agpm_w5_core.py`、`tests/test_moser_agpm_w5_integration.py`：119 項 W5 本機測試，另含 W0–W4 共 304 項回歸。

## 數學邊界

- 主案例八邊形面積 `2145/512`，與現有 Moser 最佳上界相比極弱；沒有證明最優，也未提出有競爭力的新上界。
- AGPM-M1 只驗證角度胞**中點頂點**。全區間的全稱包含另由 W5 的**有理區間檢查器**核查；兩者不可混稱。
- 從有限網格轉向歸一化單位曲線類，依賴所附解析逼近引理（原稿包含證明）；尚未在 Lean/Coq 等形式系統完成機械化。
- `FINITE_ANGLE_CATALOG_INSUFFICIENT` 不能被解讀為曲線無法放置或猜想反例；`E(2)` 中的反射證書不得直接計入 `SE(2)`。
- 增量只包含離線本機驗證結果；Windows Python 3.14.5 是否通過，必須以實際 Windows 回報為準。`SHA-256` 確保位元完整性，不代替數學證明。

## 來源驗證

```powershell
$env:PYTHONPATH="src"
python -B scripts/validate_moser_w5_source.py
python -B -m unittest discover -s tests -p "test_moser_agpm_w5_*.py" -v
python -B scripts/run_agpm_moser_w5.py
python -B scripts/verify_agpm_moser_w5.py
```

完成本地驗收後，可檢查 `git status --short`、`git diff --check`，再由本地代理決定是否提交 13 個新檔案與第 14 個生成的收據。**本次封包製作未遠端推送或改動 GitHub。**
