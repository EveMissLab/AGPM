# M23｜Windows Python 3.14.5 本地驗收契約

父提交：`a7f959297973b8638e5ee7103ab8c5cf80b42b4d`，僅新增 M23 檔案，M0～M22 正典與 Moser、RH、BSD 工作樹不動。

從已解壓的 M23 ZIP 根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M23_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M23" -FullHistory
```

- **先決條件：** `AGPM-M23` 需是由 M22 提交建立的獨立 Git worktree，包含原 M22 及其祖先完整展開原始資料。
- M23 261 項單元／反篡改測試、30 份接受的來源證書、4 份 UNKNOWN 及決定性重播；壓力測試不得當作數學證明。
- 本地驗收須核對父提交及 11 筆原始檔 SHA-256；缺檔或資料變更要 fail closed。
- `-FullHistory` 呼叫 M22 原始 `run_local_validation.ps1 -FullHistory`，由它獨立執行 M22 至 M0 的全部舊測試、證書與發行清單；不用本輪新程式代替舊 Checker。
- 完整回歸預期 2,855 項單元測試，當中 M23 為 261 項，M0～M22 原有 2,594 項；非 unittest 的來源／壓力驗證不能重複加到計數。
- 本輪已驗收的環境是模型容器 Python 3.13.5，**不是** Windows 3.14.5；後者須以真實執行 stdout 與退出碼判準。
- M23 腳本不提交、合併、推送 Git 或寫入既有原始檔案。`-FullHistory` 原版歷史腳本運作時可能會讀取歷史 manifest；必須保留原始位元組。

對於無效來源，應傳回 `REJECTED_SOURCE`；對於合法但未通過局部覆蓋的來源，保留 `UNKNOWN`。禁止升級 `RH`／`GRH`／`BSD`／`Lean`／`GENERAL_CAD` 標記。
