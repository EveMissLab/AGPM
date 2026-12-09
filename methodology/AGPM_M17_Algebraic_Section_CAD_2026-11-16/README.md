# AGPM–M17：實代數臨界截面與二維 CAD 精確提升

**日期：** 2026-11-16  
**研究主線：** 通用幾何證明證書 AGPM，從 M16 已驗收提交 `8c7c479e5f51c35463c543242ffda8ea13967eb9` 派生  
**父分支：** `feat/agpm-m16-vertical-affine-cad`  
**新分支建議：** `feat/agpm-m17-algebraic-section-cad`  
**狀態：** 模型環境 Python 3.13.5 已通過可重播預驗收；Windows Python 3.14.5 需本地獨立驗收。

## 已完成能力

M17 沿用 M16 的二維垂直仿射來源語言，將先前只允許有理臨界根的限制升級成精確實代數根隔離：包括平方自由投影、全實根數 Sturm 證書、代數根上的多項式符號判定、零化纖維、重合垂直根組、開／閉邊界和原始閉合存在或全稱語義。

本次固定案例：M16 44 份原始來源（42 份保留原真值，2 份原 UNKNOWN 新取得證書），另 12 份新增來源；合計 56 份完整來源、65 個逐來源實臨界根與 630 個二維符號胞。9 份 M15 根數交叉收據由原 M15 Checker 獨立重驗。`M17` 不是任意維度 CAD 或一般實閉域量詞消去器。

## 交付內容

- `M17_DELTA_ONLY/paper/`：正式 UTF-8 Markdown 論文。
- `M17_DELTA_ONLY/src/agpm_m17/`：獨立 Checker、候選生產器、M15 橋接及 4 個來源 SHA 釘選的上游參考檔。
- `M17_DELTA_ONLY/fixtures/`：56 份原始來源。
- `M17_DELTA_ONLY/evidence/`：全部證書、M15 跨版收據、M16 相容性、SymPy 額外交叉核對、預驗收與測試日誌。
- `M17_DELTA_ONLY/references/`：M15／M16 固定原始來源及祖先提交。
- `M17_DELTA_ONLY/scripts/`：獨立重播、位元組決定性、上游來源核對、Windows 一鍵驗收及單一來源 CLI。
- `SHA256_MANIFEST.json` 與 `verify_release.py`：發行檔案、UTF-8、數學符號分隔符驗證。

## 模型環境單獨驗收

```powershell
$env:PYTHONPATH = ".\M17_DELTA_ONLY\src"
python -m unittest discover -s .\M17_DELTA_ONLY\tests -p "test_*.py" -q
python .\M17_DELTA_ONLY\scripts\check_independent.py
python .\M17_DELTA_ONLY\scripts\check_determinism.py
python .\M17_DELTA_ONLY\scripts\verify_parent.py
python .\verify_release.py
```

## Windows Python 3.14.5 與原始 Git 歷史驗收

請在**獨立 Git worktree**（不要干擾 Moser 工作樹）由 M16 `8c7c479...` 建立 M17 分支，再於 ZIP 解壓後的封包根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M17_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M17" -FullHistory
```

該腳本不會自動提交、推送或合併，且刻意避開 M15 歷史 `.ps1` 的字串插值缺陷。執行詳見 `M17_DELTA_ONLY/docs/WINDOWS_LOCAL_ACCEPTANCE.md`。

**限制：** 即使全部來源測試通過，也只驗證明確受限語言的證書，不能宣告通用 CAD、RH、GRH、BSD 或 Lean／Coq 機械形式化證明已完成。
