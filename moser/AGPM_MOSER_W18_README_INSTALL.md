# AGPM × Moser W18｜旋轉相依量化誤差證書（只增不改）

**父分支：** `feat/agpm-moser-w17-directional-mesh-tubes`  
**父 Git 提交：** `ab0c62366e88c09077f63ebb8f509d0b345c2564`  
**建議新分支：** `feat/agpm-moser-w18-cayley-angle-resolved-rounding`  
**狀態：** `CONDITIONAL_W15_VERIFIED_SELECTED_CELLS_W17_SUPPORT_TRANSFER`；尚待 Windows 原生全歷史驗收。

## W18 實作功能

- W15 原始 677 條來源的角度使用必須確實落於四個指定 Cayley 胞：0、8、16、24；40 條前綴另核對 33／6／1 使用次數。
- 準確分別認證弦線插值（旋轉安全 Euclidean bound）與量化方格（依所選角度旋轉的 support function）。
- 每個法向以四符號有理二次式認證四胞全區間、上界格點最小性及前一格有理反例。
- 由 W17 精確支撐線和既有放置取得新凸八邊形。主案例面積從約 2.995728823 改善至約 2.882300503。
- 生產器 `moser_w18_core`、`moser_w18_prover` 與獨立檢查器 `moser_w18_checker` 分離；後者**不匯入 W18 的 producer 或 core**。
- `w18_parent_gate.py` 先重播 W15/W16/W17 原始證書、驗證四個原始角度胞及 Git 父提交，才允許以完整父條件評價 W18。

**本輪不宣稱：** 重新搜尋 677 條路徑、接受所有旋轉角、已完成 Lean／Coq、Moser 最優性證明、競爭性面積界限或通用 CAD。

## 安裝準備

請先確認 W17 已提交且工作樹乾淨。從 W17 提交建立新的本地分支，不要從 RH、BSD、AGPM M13～M25 或 `main` 直接覆寫 W18。

```powershell
cd '<WORKSPACE>\AGPM'
git status --short
git switch -c feat/agpm-moser-w18-cayley-angle-resolved-rounding ab0c62366e88c09077f63ebb8f509d0b345c2564
```

將本 ZIP 解壓到 AGPM 倉庫**外部**目錄，在解壓目錄根目錄執行：

```powershell
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM'
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM' --apply
```

第一次為安全乾跑；第二次只新增 14 個文件；若來源 SHA-256、W17 父收據或目標目錄不符，**拒絕安裝**。

## Windows 3.14.5 驗收

```powershell
powershell -ExecutionPolicy Bypass -File '<WORKSPACE>\AGPM\scripts\run_moser_w18_windows_validation.ps1' -RepoRoot '<WORKSPACE>\AGPM'
```

執行順序：

1. 正典 UTF-8／LF、唯一 `$`／`$$` delimiter 與 PS5.1 匯入檢查。
2. W15、W16 原版來源／放置驗證，W15 677 條原始角度使用的 4 胞證明閘，W17 兩份原始收據與 Git 父祖先驗證。
3. 產生 W18 完整與預算參照收據。
4. 回歸 W0–W17 的 1,318 項歷史測試；新增 W18 的 92 項測試（**預期總數 1,410**）。
5. 使用 W18 專用的獨立 Checker 重播兩份新證書。

可追加 `-Quick` 跳過歷史測試，但**不跳過原始 W15/W16/W17 父證書閘**。`-Quick` 通過不得宣稱完整 Windows 歷史驗收。

本交付使用 Python 標準函式庫、離線運作，不連接網路、不自動 commit／push，也不修改 AGPM 正典、其他研究 ZIP、RH、BSD 或 `main`。

## 成果歸檔

Windows 完整驗收通過後，新增檔案及新生成的 `evidence/AGPM_MOSER_W18_REFERENCE_REPLAY.json` 可以提交到獨立 W18 分支。請不要把原有未追蹤的 M13–M25 ZIP 或模擬檔加入 commit。

正式研究來源為 `docs/agpm/AGPM_MOSER_W18_FORMAL_SOURCE_2026-11-18.md`，不能從聊天渲染內容反向重建原始公式。
