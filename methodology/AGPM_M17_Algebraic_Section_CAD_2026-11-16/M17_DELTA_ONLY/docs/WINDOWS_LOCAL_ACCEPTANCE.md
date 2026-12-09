# AGPM–M17 Windows Python 3.14.5 完整驗收

此文件假定工作樹 `<WORKSPACE>\AGPM` 目前有 Moser 作業，因此**請使用獨立 Git worktree**，不得切換或清理原工作樹。

父提交已釘選為 `8c7c479e5f51c35463c543242ffda8ea13967eb9`。

```powershell
git -C "<WORKSPACE>\AGPM" worktree add -b feat/agpm-m17-algebraic-section-cad "<WORKSPACE>\AGPM-M17" 8c7c479e5f51c35463c543242ffda8ea13967eb9
```

解壓 ZIP 後，**在封包根目錄**執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M17_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M17" -FullHistory
```

此腳本新建的所有日誌應保存在工作樹之外；它只讀取本輪來源，不修改任何歷史檔案、不自動推送、不自動合併。`-FullHistory` 模式的理想測試數為 M17 新增 458 項，M16 69 項，M15 218 項，M14 205 項，M13 49 項，M0～M12 680 項；**實際以 Windows stdout 和退出碼為準，不在發行前預先宣告其通過**。

`verify_parent.py` 需確認 M16 是當前 HEAD 的祖先，並對 11 份歷史來源逐位元組核對。M16、M15、M14、M13、M0～M12 原始 Checker 與發行 SHA 應依其既有規範重播。M15 原始 `.ps1` 曾有 `$LASTEXITCODE:` 字串插值語法缺陷；本輪不呼叫該腳本，直接調用其 Python 檢查器與歷史測試，且本輪腳本使用 `${LASTEXITCODE}`。

若 Windows 發生任何驗收錯誤，請保存原始 stdout/stderr、退出碼、Python 解譯器版本與失敗命令，保持發行 ZIP 與歷史證據位元組未改動。若需要修補，請建立新版 delta，而非直接修改已發行的 SHA 清單。

研究主張依然是：`GENERAL_CAD=false`、`GENERAL_QE=false`、`LEAN=false`、`RH=false`、`GRH=false`、`BSD=false`。
