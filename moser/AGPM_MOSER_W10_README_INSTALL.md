# AGPM × Moser W10 — 增量安裝與精確幾何證書

**名稱：** W10 — Refined Cayley Subcell Reassignment and Uniform Support Descent  
**父版本：** W9 `feat/agpm-moser-w9-joint-facet-translation`，父收據 SHA-256 為 `2d85398cb90ecde912188fa1c7eaa079c1d74fd42a7f8a1601974f52e9db488f`。  
**建議新本地分支：** `feat/agpm-moser-w10-refined-cayley-subcells`。  
**版本日期：** 2026-11-16。  
**安裝策略：** 只新增 13 個檔案，禁止覆蓋既有 AGPM、Moser W0–W9、RH 或 M13+ 原始檔案；不進行網路操作、不做遠端推送。

## 前置條件

1. 先將已完成 Windows 驗收的 W9 **13 個增量檔案＋1 個參照收據**提交至目前 W9 分支。
2. 不能將未追蹤的 AGPM M13–M16（或其後版本）ZIP 混入 W9 提交。
3. 從 W9 已提交的父版本建立本地 `feat/agpm-moser-w10-refined-cayley-subcells`。
4. 安裝器在 dry-run 階段核對 W9 參照收據的精確 SHA-256，並確認 W9 完整主證書的所需欄位。數學有效性的完整核查由後續 W9 獨立 checker 完成。

## 安裝

將 ZIP 解壓到任意工作目錄，切換至**解壓根目錄**後執行：

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

然後執行 Windows 原生完整驗收：

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w10_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

若先驗證 W10 本身而不重跑 W0–W9（**不是完整回歸**），可加 `-Quick`；W9 參照收據與 W10 完整原生核查仍然會執行。

只有驗收通過後才建議提交 13 個新檔案與生成的 `evidence/AGPM_MOSER_W10_REFERENCE_REPLAY.json`，**不要**使用不受控的 `git add .` 把其他研究 ZIP 一併提交。無須先推送 GitHub。

## 數學證書範圍

- **1089 條**精確 W3 曲線網格路徑，以有理數獨立重建；使用四個原有 SE(2) Cayley 母胞的八等分，共 **32 個閉子胞**。
- 每條網格路徑可重新選一個子胞與一個有理平移，平移在該胞全部實數參數間保持不變。
- 八個支撐面共同內移 **57/65536** 後，完整有限網格覆蓋仍通過；精確新面積 `16483540735186143435863/4206787842920027258880`，約 **3.918319951**，較 W9 下降約 **0.17395%**。
- 下一格 **58/65536** 在固定 32 子胞目錄中首次找不到平移的網格路徑索引是 **5**；只代表本搜尋目錄的失敗，不是一般 SE(2) 放置不可能性。
- 附加 40 條路徑的預算案例，只能認證路徑前綴，不能聲稱完整字典覆蓋。
- `moser_w10_checker.py` 不匯入 W10 的產生器或核心，會重新重建全部多邊形、角度外包絡、路徑和平移不等式。
- **不宣稱** Moser 最優值、競爭性新界限或已完成 Lean／Coq 形式化。

## 研究用單獨重播與原生整合的區別

在沒有 W9 原生參照收據的環境，可以使用：

```powershell
python scripts/run_agpm_moser_w10.py --standalone-smoke
python scripts/verify_agpm_moser_w10.py --standalone-smoke
```

但此時會明確輸出 `PARENT: NOT ATTESTED`。它驗證的是 W10 的精確幾何與有限路徑收據，**不能冒充 W9 → W10 的完整原生證書鏈已在該機完成**。Windows 完整腳本不使用這個繞過參數。
