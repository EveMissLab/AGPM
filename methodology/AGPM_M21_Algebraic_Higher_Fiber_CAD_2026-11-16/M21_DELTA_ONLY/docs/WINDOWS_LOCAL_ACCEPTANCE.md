# AGPM–M21｜Windows Python 3.14.5 本地驗收契約

## 前提

- 以 M20 GitHub 提交 `0114f9eb0c19f9a332abdef1fe053c4a4c042740` 建立**獨立 worktree**，確保 Moser、RH、BSD、`main` 沒有被更動。
- 本 ZIP 為追加 `M21_DELTA_ONLY/`、README、manifest 等，**不應以 ZIP 覆蓋 M20 原正典**。`M21_DELTA_ONLY/src/agpm_m20/` 六個檔案是逐位元組釘選的執行依賴副本，必須和 M20 原始 SHA-256 一致。
- Python 3.10+、標準函式庫。Windows Python 3.14.5 為目標環境；發行本身只能宣告本環境預驗收已執行，不能宣告本地驗收成功。

## 新增獨立 worktree

```powershell
git -C "<WORKSPACE>\AGPM" worktree add -b feat/agpm-m21-quadratic-algebraic-higher-fiber-cad "<WORKSPACE>\AGPM-M21" 0114f9eb0c19f9a332abdef1fe053c4a4c042740
```

解壓 M21 ZIP，從**解壓後的封包根目錄**執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M21_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M21" -FullHistory
```

若 Python 不在 PATH，可加入 `-PythonExe 'C:\path\to\python.exe'`。運行中嚴禁修改原始 `fixtures/`、`evidence/`、SHA-256 清單；來源若有修改，該次驗收應拒絕通過而非自動修復。

## 每一道驗收的獨立證據

1. 新增 M21 單元與對抗測試：`Ran 238 tests ... OK`。以實機 stdout 為準。
2. 新版獨立 Checker：42 份被接受；17 個 M20_NATIVE、25 個 ALGEBRAIC_LIFT，52 個逐來源二次代數截面，743 個新路由符號胞。
3. 固定來源決定性重播：46 個 fixtures、42 CERTIFIED、4 UNKNOWN，canonical 位元組完全一致。
4. 有界否證壓力：60 題，50 CERTIFIED、10 UNKNOWN，50 個偽造相反結論被拒絕，1,750 個有理樣本點僅作否證。
5. M20 親本 SHA-256：34 個原始資料與程式檔案；逐一核對 GitHub 工作樹的原始 bytes，祖先提交為 `0114f9eb...`。
6. M21 正典 UTF-8、唯一 `$...$`／`$$...$$` 數學分隔符及全部 SHA-256。
7. `-FullHistory` 額外重驗原始 M20 Checker、M19 原始決定性 Checker、M18～M15 原版 Checker 及各自發行驗證，最後重新執行 M20～M0 全量歷史測試（2,216 項），預期連同 M21 新增 238 項為 **2,454 項**。

除非實機完成整個 `-FullHistory` 流程並確保退出碼全部為零，不能標記 Windows full-history PASS。

## 研究與操作界線

- 若獨立 Checker、來源 pin 或 byte determinism 未通過，任何 `truth` 都不得作為有效證書。
- 本版只支援不可約二次代數基底及最多四次垂直纖維的受限 well-oriented 新路線；高次無理基底、泛型共有因子、重複判別式等不能聲稱已證。
- `RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`、`GENERAL_QE=false`。
- 腳本**不會**自行 commit、push、建立 PR、修改 `main` 或變更其他 worktree。
- 如本地完成驗收，可在 M21 獨立分支 commit，再由使用者或本地代理決定是否 push；已封存的原始 M20 檔案不得覆蓋。
