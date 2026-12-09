# AGPM × Moser W11 — 增量整合與驗收

**版本：** W11 — Exact Cayley Quadratic / 61 Rational Angle Cells  
**父版本：** W10 `feat/agpm-moser-w10-refined-cayley-subcells`（由使用者 Windows 驗收，**尚未由本輪提交**）。  
**父完整收據 SHA-256：** `133130ae77d3a17adf0aed80e7e61395737c59923ee2122eb63ce1d8ccd39358`。  
**日期：** 2026-11-16。  
**策略：** SHA-256 實際檔案鎖定、只增不改、不推送 GitHub、不碰 AGPM M13–M18 或 RH。  
**正式數學原稿：** `docs/agpm/AGPM_MOSER_W11_FORMAL_SOURCE_2026-11-16.md`。

## 1. Git 與檔案安全

先將已驗收的 W10 增量檔案與 `evidence/AGPM_MOSER_W10_REFERENCE_REPLAY.json` 提交至 W10 分支，**排除未追蹤的 M13–M18 ZIP**。從該提交建立**新本地分支**：

`feat/agpm-moser-w11-exact-cayley-quadratic`

將此 ZIP 解壓至 AGPM 倉庫之外的工作目錄，從**解壓根目錄**執行：

```powershell
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM'
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM' --apply
```

安裝器會對 W10 父收據做 byte-canonical SHA 核對，確認 W10 完整主案例存在且路徑與面積正確，核對每個新增檔案 SHA-256；任何已存在的目的檔都會拒絕覆寫，正式安裝不進行網路操作。

## 2. Windows 完整驗收

```powershell
powershell -ExecutionPolicy Bypass -File '<WORKSPACE>\AGPM\scripts\run_moser_w11_windows_validation.ps1' -RepoRoot '<WORKSPACE>\AGPM'
```

此命令會執行 UTF-8 正典原稿檢查、AGPM-M1 導入、W10 父收據獨立重播、W0–W10 歷史測試、W11 測試與兩份 W11 證書生成／獨立重播。由於 W5–W10 回歸時間較長，可在**預檢**時使用 `-Quick`，但 `-Quick` 不代表完成 W0–W10 全歷史驗收。

成功後，僅提交增量文件與生成的 W11 參照收據；不可直接 `git add .` 將 M13–M18 ZIP 一併納入。此封包不含任何自動 commit／push。

## 3. 數學研究內容

- W10 的 32 個閉 Cayley 子胞全部保留；新增 29 個正寬度有理區間，合計 **61** 個候選角度胞，全部限 `SE(2)`。
- 對 W3 明示的 **1,089** 條有限網格曲線，為每條找到一個候選角度胞與一個精確有理平移；平移在該胞所有實數參數值上不變。
- 最終包含性**直接依有理二次多項式的閉區間最大值判準**驗證，而非只相信三角函數的分開外包絡。
- 支撐面共同有理內移由 W10 的 `57/65536` 推進至 W11 的 `87/65536`，精確面積 `2503201126030615304295811/639431752123844143349760`，約 **3.914727596**。
- 40 條路徑使用新增角度胞。對下一步 `88/65536`，首個有理外包絡搜尋缺口在索引 0，**不是一般放置不存在證明**。
- 只有固定有限字典與所聲明誤差管的 Python 證書，**不代表 Moser 最小面積或競爭性新上界**。

## 4. AGPM M15 可選的原生交叉驗證

W11 主證書不要求 M13–M18 程式安裝到 Moser 分支，也不冒充已通過原生 M15。若另有本地**已驗收**的 AGPM-M15 worktree 或解壓原始碼，可在 Windows 驗收加上：

```powershell
powershell -ExecutionPolicy Bypass -File '<WORKSPACE>\AGPM\scripts\run_moser_w11_windows_validation.ps1' -RepoRoot '<WORKSPACE>\AGPM' -Quick -M15Src '<WORKSPACE>\AGPM-M15\AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15\M15_DELTA_ONLY\src'
```

也可獨立執行 `scripts/check_moser_w11_m15_optional.py --m15-src ...`，將少數符合 M15 64-bit 資源限制的**真實 W11 葉節點**轉成 M15 `FORALL` 來源，呼叫原生 Producer 及獨立 Checker。沒有原始 M15 源碼時此命令明確失敗，不會假報 PASS；這項可選檢查不是完整 1,089 條路徑的 M15 原生證明。

## 5. 單獨煙霧測試與完整父版本的區分

在沒有 W10 父收據的相容環境，僅允許研究用：

```powershell
python scripts/run_agpm_moser_w11.py --standalone-smoke
python scripts/verify_agpm_moser_w11.py --standalone-smoke
```

此模式將明確輸出 `PARENT: NOT ATTESTED`。正式 Windows 全量驗收必須移除該旗標並對原始 W10 收據與數學證書重新核驗。
