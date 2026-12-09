# AGPM–M16：二維垂直仿射 CAD 投影與全域來源證書

**基準：** [AGPM M15 `cc696fd`](https://github.com/kakon77777-commits/AGPM/commit/cc696fda121b3dd6aa5a0e0fcb7b703eebb1908c)。本包只提供 M16 新增檔案，不修改 M0～M15、RH 或 Moser 研究。2026-11-15。

## 已驗證的實作範圍

- 兩個完整實數座標；原子 $a(x)y+b(x)\triangleleft0$，$a,b\in\mathbb Q[x]$，支援有限布林組合、來源矩形開閉端點與外層 `EXISTS`／`FORALL`。
- 按垂直仿射族足夠的投影因子做平方自由化、Sturm 實根全數核對；**只有全部臨界基底實根均可認證為有理數時，才產生真正二維全域證書**。
- 42 筆原生來源證書、370 個二維符號胞，另外 2 個無理臨界根來源保留 `UNKNOWN`；另外 350 組固定隨機偽證測試與 25,353 個格點反例檢查。
- 九筆 y-independent 来源各以原版 M15 及 M16 的**不同 Checker** 審查，核對語義真值一致。
- 不同的稠密生成器與稀疏獨立 Checker，並有偽造證書拒絕測試。額外 SymPy 只做診斷，不進入可信核心。

這是受限的 CAD 子系統，不是一般二元 CAD、完整實閉域量詞消去、Lean／Coq 驗證，也不是 RH、GRH、BSD 或 Moser 的證明。

## 完整內容

`M16_DELTA_ONLY/paper/`：可提交 UTF-8 Markdown 原始論文。  
`M16_DELTA_ONLY/docs/`：來源型別、數學引理、準入門檻與驗收說明。  
`M16_DELTA_ONLY/src/agpm_m16/`：生成器、獨立 Checker、M15 來源適配器與 M15 交叉 Checker。  
`M16_DELTA_ONLY/fixtures/`：44 份來源 JSON。  
`M16_DELTA_ONLY/evidence/`：42 份正式收據、9 份跨 M15 收據、案例索引、測試日誌與可重播證據。  
`M16_DELTA_ONLY/references/`：M15 commit 與七份上游 SHA-256。  
`M16_DELTA_ONLY/scripts/`：Python CLI、決定性檢查、原始來源釘選、Windows 一鍵驗收。  
`verify_release.py`／`SHA256_MANIFEST.json`：每個發行原稿檔案的位元組認證。

## Python 本環境預驗收

解壓後從**包根目錄**執行：

```powershell
$env:PYTHONPATH = '.\M16_DELTA_ONLY\src'
python -m unittest discover -s .\M16_DELTA_ONLY\tests -p 'test_*.py' -q
python .\M16_DELTA_ONLY\scripts\check_independent.py
python .\M16_DELTA_ONLY\scripts\check_determinism.py
python .\verify_release.py
```

## Windows 3.14.5 原始來源全量驗收

請在獨立 worktree 派生新分支（只新增 M16 檔案、不可覆寫歷史檔案）：

```powershell
git -C '<WORKSPACE>\AGPM' worktree add -b feat/agpm-m16-vertical-affine-cad '<WORKSPACE>\AGPM-M16' cc696fda121b3dd6aa5a0e0fcb7b703eebb1908c
```

解壓 ZIP 後，在封包根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M16_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM-M16' -FullHistory
```

本腳本不用 M15 原先有 `$LASTEXITCODE:` 插值問題的 `.ps1`，而會直接重新執行 M15 來源檢查程式及 M15、M14、M13、M0～M12 歷史測試。它不會推送 GitHub、不合併 `main`，也不改動 Moser 工作樹。提交前請保留原始檢查器 stdout/stderr 及來源提交 SHA。

**來源狀態：** 本包在模型 Linux/Python 3.13.5 預驗收；Windows Python 3.14.5 真機驗收尚未在本環境執行。對任何無理 x 臨界根或未支援語法，回報 `UNKNOWN` 而非杜撰數學結論。
