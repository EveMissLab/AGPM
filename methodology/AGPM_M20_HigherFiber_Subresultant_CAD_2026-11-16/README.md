# AGPM–M20｜Higher-Fiber Exact Subresultant CAD Certificates

**發行日期：** 2026-11-16。**上游基準：** M19 `e38901a5b547b27e3724bf1da5de27d0a27f4ad1`（已包含 Windows 決定性排序修補）。

這是**加法式**研究封包，唯一增量為 `M20_DELTA_ONLY/`，沒有修改 M0～M19、Moser、RH、BSD 或 `main`。

## 本輪完成的範圍

- 二維 $\mathbb R^2$ 上對 $y$ 次數最多 4、對 $x$ 各係數次數最多 2 的受限多項式來源。
- 完整 Sylvester 行列式次結果式係數鏈；產生器按行、Checker 按列重算。
- 有理基底臨界截面與完整高次垂直 Sturm 根隔離；在該受限域內給出真正的存在／全稱證書。
- `UNKNOWN` 接納規則：泛型重根／共因子、無理基底臨界根、預算超限不提升成已證結果。
- M19 上游 12 項來源位元組釘選與父提交祖先鏈（Windows 本地需提供 `-RepoRoot`）。

此包**不是**一般 CAD，也不實作任意混合量詞消去或 Lean/Coq 機械驗證。

## 發行內容

`M20_DELTA_ONLY/paper/` — 正式 UTF-8 Markdown 原稿。

`M20_DELTA_ONLY/docs/` — 數學契約、幾何域缺口與 Windows 驗收。

`M20_DELTA_ONLY/src/agpm_m20/` — 有理多項式、Sturm、次結果式候選、獨立 Checker。

`M20_DELTA_ONLY/fixtures/` — 正反例與 UNKNOWN 的原始 JSON。

`M20_DELTA_ONLY/evidence/` — 固定來源證書、索引、壓力否證與可選 SymPy 審計。

`M20_DELTA_ONLY/scripts/` — 產生、重播、驗收、SHA 祖先釘選、Windows 腳本。

`M20_DELTA_ONLY/tests/` — 單元與對抗測試。

`SHA256_MANIFEST.json` — 發行清單（不自包含，也不包含 ZIP 本體）。

## 離線預驗收（Python 3.10+ 標準函式庫）

在**已解壓的封包根目錄**：

```powershell
$env:PYTHONPATH=(Join-Path (Get-Location) 'M20_DELTA_ONLY\src')
python -m unittest discover -s .\M20_DELTA_ONLY\tests -p 'test_*.py' -q
python .\M20_DELTA_ONLY\scripts\check_independent.py
python .\M20_DELTA_ONLY\scripts\check_determinism.py
python .\M20_DELTA_ONLY\scripts\check_stress.py
python .\verify_release.py
```

## Windows Python 3.14.5 完整歷史驗收

```powershell
powershell -ExecutionPolicy Bypass -File .\M20_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM-M20' -FullHistory
```

建議從 `e38901a5` 建立獨立 M20 worktree，詳細流程見 `M20_DELTA_ONLY/docs/WINDOWS_LOCAL_ACCEPTANCE.md`。上游 M19 **必須使用 GitHub 已修補展開檔案**，不能拿未修補原 ZIP 覆蓋；本封包不會改動任何 Git 分支，也不會自動 push。

**聲稱邊界：** `RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`、`MULTIVARIATE_QE=false`。本地 Windows 未執行前，不標記 `WINDOWS_FULL_HISTORY_PASS`。
