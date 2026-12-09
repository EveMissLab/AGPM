# AGPM–M19 Windows Python 3.14.5 本地全量驗收

**父 SHA：** `9c428d4c0c105c6987249c711b0d3b6c851d116c`（M18 已驗收）。

新工作樹例子（不得改動目前 Moser、RH、BSD 或 `main`）：

```powershell
git -C "<WORKSPACE>\AGPM" worktree add -b feat/agpm-m19-degenerate-quadratic-cad "<WORKSPACE>\AGPM-M19" 9c428d4c0c105c6987249c711b0d3b6c851d116c
```

解壓 ZIP 後，在封包根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M19_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M19" -FullHistory
```

或設定 `-PythonExe` 指向 Windows Python 3.14.5 的實際執行檔。腳本唯讀重播，不建立 Git 分支、不提交、不推送、不修改歷史檔案，並保留原本環境的 `PYTHONPATH` 與 `PYTHONDONTWRITEBYTECODE`。

完整通過後可由本地代理另行提交**新的追加檔案**到 M19 分支；原始 M18 及其 38 份成功收據、三份 UNKNOWN、M0～M17 版本不能覆寫或變更。維持 `RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`。

請保存 Windows Python 版本、全部 stdout/stderr 與每項實際退出碼。若某個原始 Checker 因工作樹缺少檔案而失敗，不允許以 M19 自己的來源摘要冒充通過。
