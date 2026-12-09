# AGPM–M25｜Windows Python 3.14.5 獨立驗收

1. 以原版 M24 提交 `46144a6bcf695b1b91702a38b354898630812162` 建立獨立 worktree，勿覆蓋 `main`、Moser、RH、BSD 或任何既有分支。
2. 從 ZIP 解壓 `AGPM_M25_Conditional_Semantic_Proof_Graph_2026-11-18`，放於該 worktree 的新資料夾（不可覆寫 M24 原始資料夾）。
3. 在新封包根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M25_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM-M25' -FullHistory
```

4. 本輪新測試預期 311 項，舊版 M0～M24 全歷史 3,176 項，總計 **3,487** 項。歷史部分是呼叫 M24 原本的 Windows 驗收腳本；不能只因新測試通過便宣稱全歷史已通過。
5. 釋出 `SHA256_MANIFEST.json` 於模型環境先標記 `MODEL_CONTAINER_PRELOCAL_ONLY`。Windows 3.14.5 回歸成功後，新增獨立 Windows 收據，**不要就地修改歷史發行清單或未修補 ZIP**。
6. `verify_parent.py` 預期檢查 M24 Git 祖先、M24 原 Manifest 項目數以及 31 筆封存 vendor 原始位元組及 repo 實體檔案。完整模式需要上游檔案及原版腳本存在。
7. 整個腳本不執行 Git commit、Git push 或 Git merge。
