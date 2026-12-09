# M20｜Windows Python 3.14.5 本地驗收與 Git 分支隔離

## 基線

父提交必須是 `e38901a5b547b27e3724bf1da5de27d0a27f4ad1` 或其後代。M19 已修補的展開目錄，而非前版 ZIP，才是唯一可信 Git 歷史版本。釘選的 `build_reference.py` SHA256 應為 `79b9ec1fe47aaa1bd95d06cc48fc3a958060553ad5b1ce3714ce4a2e501aeeee`。

建議獨立工作樹（請先確認名稱未被使用）：

```powershell
git -C "<WORKSPACE>\AGPM" worktree add -b feat/agpm-m20-higher-fiber-subresultant-cad "<WORKSPACE>\AGPM-M20" e38901a5b547b27e3724bf1da5de27d0a27f4ad1
```

M20 ZIP 解壓後，在其根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M20_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M20" -FullHistory
```

## 驗收項目

1. M20 精確算術、決定性與反篡改 unittest；以本地 stdout 回報的實際數量為準。
2. 每份高次固定來源證書與 `UNKNOWN` 之分離；獨立 Checker 重算所有次結果式、臨界根與二維胞。
3. SHA-256 清單與正典 UTF-8 Markdown（無 BOM、LF、僅 `$...$`／`$$...$$`）。
4. 確定性重播 + 反例壓力收據；壓力取樣僅供否證。
5. 唯讀檢查 M19 父提交在祖先鏈、12 份上游來源檔案 bytes/sha 正確。上游 `.zip` 不得因未包含修補而代替展開目錄。
6. `-FullHistory` 再跑 M19 原證書、M18～M15 原 Checker、所有 M19～M0 測試，確認不影響舊演算。

**執行及提交限制**：ZIP 本身不會修改 Git。使用者本地獨立工作樹可以在全部驗收後以新提交推送**新分支**，但不能覆蓋、rebase 或 merge M19、Moser、RH、BSD、`main`。新結果不構成通用 CAD／Lean／RH／BSD 證明。

**預驗收標記**：`M20_MODEL_PRELOCAL_PASS`（本環境）；Windows 真機完成後才允許 `M20_WINDOWS_LOCAL_FULL_HISTORY_PASS`。
