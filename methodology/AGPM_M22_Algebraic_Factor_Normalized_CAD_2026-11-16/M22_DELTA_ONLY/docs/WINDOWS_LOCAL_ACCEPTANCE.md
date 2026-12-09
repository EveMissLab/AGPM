# AGPM–M22｜Windows Python 3.14.5 驗收與隔離

## 上游基準

原始已驗收父提交：`1342e2f8bd64ec1204bda515d2141c411507e712`，GitHub 分支 `feat/agpm-m21-quadratic-algebraic-higher-fiber-cad`。此版本包含 M21 的 Windows `verify_release.py` 修補；不要用先前未修補的 M21 ZIP 覆寫父版本。

在原 AGPM 倉庫以新 worktree 建立獨立分支：

```powershell

git -C '<WORKSPACE>\AGPM' worktree add -b feat/agpm-m22-algebraic-factor-normalization '<WORKSPACE>\AGPM-M22' 1342e2f8bd64ec1204bda515d2141c411507e712
```

解壓本 ZIP 至 worktree **之外**的獨立暫存資料夾。從 M22 壓縮檔根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M22_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM-M22' -FullHistory
```

注意：`-PythonExe` 只能接受一個實際可執行路徑，若要換解譯器，請使用例如 `C:\Python314\python.exe` 的絕對檔名。

## 驗收含義

目前本環境 Python 3.13.5 預驗收。Windows 3.14.5、GitHub commit、推送均不由此發行封包預先宣告。

M22 的新 140 個單元／對抗測試 + M0～M21 2,454 項歷史測試，完整模式理論上應回報 **2,594 項**。實際仍以各輪 stdout 及 Exit Code 為準；`check_independent.py`／`check_determinism.py` 等不列入 `unittest` 數量。

驗收應確認新 54 份獨立來源證書、M21 原 42 個有效結果真值未變、四個舊 UNKNOWN 已有新證書、24 組有界對抗壓力與 1,176 點有限否證掃描。來源 SHA、Git 祖先與 10 份打包依賴 source bytes 必須通過；M21 已修補的 `verify_release.py` 也必須比對。

若 parent 缺少、SHA 不符、來源變更、證書篡改、測試或 Checker 任何一關失敗，應停止提交。不得自動修改歷史正典或自動合併 `main`。完整本地驗收、建立提交及推送由本地代理明確執行。

請保存 `python --version`、全部 Exit Code、stdout/stderr、Git commit、檔案 SHA-256、原始報告及 `working tree clean` 證據。若需要修補非數學性跨平台問題，新增提交／證據，維持既有 manifest 歷史可重播。
