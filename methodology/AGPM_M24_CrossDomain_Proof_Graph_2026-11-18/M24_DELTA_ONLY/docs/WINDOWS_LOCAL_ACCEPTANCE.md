# AGPM–M24｜Windows Python 3.14.5 最終本地驗收

請先從已驗收 M23 提交建立隔離 worktree：

```powershell
git -C "<WORKSPACE>\AGPM" worktree add -b feat/agpm-m24-cross-domain-proof-graph "<WORKSPACE>\AGPM-M24" 8154257dc567b3ca9f8195c2afa4c8a699ec0416
```

將 `AGPM_M24_CrossDomain_Proof_Graph_2026-11-18.zip` 解壓並檢查單一封包目錄，從解壓後的封包根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M24_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M24" -FullHistory
```

首次驗收應得到：

- M24 新版 `Ran 321 tests ... OK`。
- `M24_INDEPENDENT: PASS`，20 張完整跨域證明圖＋1 張跨來源合取圖。
- `M24_DETERMINISM: PASS`，原始來源與圖收據位元組重播完全相同。
- `M24_STRESS: PASS`，100 個重新封裝偽證遭拒、1,800 個有理點比對通過；`NOT_MATHEMATICAL_PROOF`。
- `M24_M23_UPSTREAM: PASS`，原版 `8154257` 祖先鏈和 19 份 byte-pin 精確相同。
- `M24_RELEASE: PASS`，正式 UTF-8 數學原始碼、跨平台排序及 SHA-256 完整。
- 串接 M23 原版 `-FullHistory`，M0～M23 歷史 **2,855** 項測試仍全部通過。
- 全部單元測試目標為 **3,176 項**，不把額外證書腳本或有限點檢查算成 `unittest`。

只在所有實測項目通過後才提交與推送；本發行本身不包含 GitHub 操作指令，絕不覆寫 M23 舊版正典或任何 Moser／RH／BSD 分支。

注意父版 M23 的 `SHA256_MANIFEST.json` 應保持歷史原樣；請另外留存 M24 Windows 驗收報告，不應回改舊版發行 Manifest。
