# M27｜Windows 3.14.5 全歷史驗收

父版：AGPM–M26 Git 提交 `dd59a03e62b0abeef12d71e389a4c4b92a2e69c4`，必須保留獨立分支、不可自動合併或覆寫其他研究。

```powershell
git -C "<WORKSPACE>\AGPM" worktree add -b feat/agpm-m27-incremental-proof-recertification "<WORKSPACE>\AGPM-M27" dd59a03e62b0abeef12d71e389a4c4b92a2e69c4
```

將 M27 ZIP 解壓到獨立目錄，從其封包根目錄執行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\M27_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M27" -FullHistory
```

預期：新增 363 項 `unittest`；固定 63 組新舊版本圖、96 份偽造圖、14 張有界規模壓力圖、來源 SHA-256 與 39 份 M26 parent pin 全通過。`-FullHistory` 另外調用已封存的 M26 原版一鍵腳本，預期 3,813 項 M0～M26 歷史測試，因此共 **4,176 項**。

`-FullHistory` 必須使用與父版一致且已裝妥的 Windows PowerShell、Python 3.14.5 及 Git 工作樹。發行前容器預驗收絕不能冒稱 Windows 已完成。
