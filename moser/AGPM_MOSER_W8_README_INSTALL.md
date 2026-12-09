# AGPM × Moser W8 — 純增量安裝與驗收

**版本**：2026-11-16；**輸出**：13 個新增檔案；不覆寫原始 AGPM、Moser W0–W7、RH、M13–M16。

## 父基準

必須先讓 W7 在 Windows Python 3.14.5 通過驗收，並由本地 Git 提交 W7 的 **13 個 delta 檔案與第 14 個 `evidence/AGPM_MOSER_W7_REFERENCE_REPLAY.json` 收據**；不得 `git add -A`，以免將 M13–M16 等研究 ZIP 誤納入提交。

W7 父證據指紋：

- 完整 W7 replay：`c4a78d19abb1035534eec6d2e50769738ff7c208055dd496f3449e16a78412b3`
- 完整下降案例的 W7 單筆證書：`4ec9921a46786c9b6d0f31c083334a79db5a879ce836fefc59638b5a14fafbb8`

從已提交 W7 的最新本地提交建立：

`feat/agpm-moser-w8-rational-normal-tilts`

## 安裝（從解壓封包目錄執行）

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

安裝器先核對 SHA-256、13 個精確檔案、父 W7 replay 指紋、來源路徑及所有目標的「不存在」要求；dry-run 不會更動工作樹。若已存在任何同名目標檔案，拒絕覆寫；不連網、不使用 GitHub Actions、不隱式提交。

## Windows 原生驗收

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w8_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

指令包含原稿編碼檢查、AGPM-M1 匯入、W0–W8 回歸、W8 證書產生與獨立重播。W8 兩組案例是完整有界格點停止及 4 步預算停止；如果任一案例被錯誤升格為全域最優，驗證器必須拒絕。

成功後預期正式收據指紋（source/certificate canonical JSON SHA-256）：

`f33e005959a02aa6129de8e0ba49fa689c14a5f10e44bbdb818ce0d5b7c87827`

本 ZIP 在 Linux Python 3.13 中使用開發用 AGPM-M1 精確仿射見證介面，測試了 73 項 W8 測試與兩份收據；開發用相容介面**不在交付內容中**，不替代已驗收 AGPM-M1 原始碼。Windows 原生結果需以本機執行輸出為準。

## 聲明範圍

這是指定 W6 角度胞、W7 支撐右端與有界有理法向傾斜格點下的精確證書。**不是**所有方向的連續最優、不是最小 Moser 蟲容器面積證明、不是前沿新界限、不是 Lean kernel 機械證明。
