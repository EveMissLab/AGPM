# AGPM × Moser W4 — 精確逐路徑剛體放置證書

**日期：2026-11-15**。本封包是 W3 已通過驗收工作樹上的 **add-only delta**，不覆蓋任何 AGPM、W0～W3、RH 正典檔案，也不執行 Git 或網路操作。

## 父版本／分支建議

1. 在 `<WORKSPACE>\AGPM` 將已完成 Windows 驗收的 W3 新增檔案及產生收據提交（目前使用者回報 W3 尚未提供新的 commit SHA，不臆造）。
2. 從該 W3 提交建立本地分支 `feat/agpm-moser-w4-pathwise-isometries`。
3. 於解壓本封包的資料夾執行：

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

4. Windows 本地驗收：

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w4_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

5. 驗收後檢查 `git status --short`、`git diff --stat`、產生收據與 `git diff --check`，再依使用者既有方式決定是否本地 commit；**不要在未驗收前自動推送或合併**。

## 內容與驗證

- 13 個新增 UTF-8 原始檔、測試與文件。檔案與 SHA-256 皆由 `SHA256_DELTA_MANIFEST.json` 綁定，安裝時重新計算。
- 正式數學原稿：`docs/agpm/AGPM_MOSER_W4_FORMAL_SOURCE_2026-11-15.md`。保留唯一 `$`／`$$` LaTeX delimiter，不從聊天畫面複製公式。
- `src/eml_t2a/agpm/moser_w4_core.py`：嚴格有理剛體矩陣、SE(2)/E(2) 群政策、矩形中心平移。
- `moser_w4_prover.py`：對 W3 網格路徑逐一產生可核算的選定取向、平移及 AGPM-M1 見證。
- `moser_w4_checker.py`：不匯入 W4 Core/Producer；使用 W3 獨立字典重建，逐路徑核對並調用 M1 既有獨立規則檢查器。
- 4 組範例：面積 `63/16` 的全 `SE(2)` 非競爭性覆蓋、未窮盡預算、有限目錄不足、僅反射的 `E(2)` 全網格覆蓋。
- `tests/test_moser_agpm_w4_core.py`、`tests/test_moser_agpm_w4_integration.py`：計 89 項。
- Windows 腳本會重跑 W0–W4 五組測試、證書產生、外部收據獨立驗證；不使用 CI。

## 本輪核准／禁止的數學宣稱

可以宣稱：在指定有限字典與已陳述的網格逼近解析引理下，面積 `63/16` 的示範矩形確實有一個保方向逐路徑覆蓋證書；本方法與普通面積上界相比非常保守。**不可**宣稱新的競爭性 Moser 上界、最優性、Lean/Coq 證明或有限取向目錄外的不存在性。受限 Python Checker 的可信性仍需獨立程式碼審核與機械形式化。

## 命令與路徑注意

預設證書會寫入 `evidence/AGPM_MOSER_W4_REFERENCE_REPLAY.json`，安裝增量本身不含這份執行產物；你可在本地驗收後另行納入 Git。增量 ZIP 的本地 smoke summary 不是 Windows 驗收結果。
