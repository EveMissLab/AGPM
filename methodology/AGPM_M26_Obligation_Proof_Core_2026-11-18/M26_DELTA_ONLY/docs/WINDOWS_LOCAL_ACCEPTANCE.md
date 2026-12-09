# AGPM–M26｜Windows 3.14.5 本地全量驗收契約

父版本：`947a6fe66ddb2b4a89751c7fc35e725d54c89c47`；建立獨立 worktree `feat/agpm-m26-obligation-proof-core`，不修改 M25、Moser、RH、BSD 或 main。

```powershell
git -C "<WORKSPACE>\AGPM" worktree add -b feat/agpm-m26-obligation-proof-core "<WORKSPACE>\AGPM-M26" 947a6fe66ddb2b4a89751c7fc35e725d54c89c47
```

將本 ZIP 解壓至獨立目錄，在解壓得到的封包根目錄執行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\M26_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M26" -FullHistory
```

本版必須先執行新測試、M26 全量來源 Checker、獨立出口 Checker、決定性重播、對抗壓力、數學原始碼與發行 SHA、M25 35 檔 pin；`-FullHistory` 另呼叫 M25 原版的完整驗收腳本。M25 原版與祖先 M0～M24 保持唯讀。

**本環境預驗收**不是 Windows 實測。只有本地執行 `-FullHistory` 且收到完整 PASS 紀錄，才可宣告 Windows 已驗收。
