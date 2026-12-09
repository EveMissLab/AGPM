# AGPM–M28 Windows 本地驗收

**先決條件：** GitHub M27 修補後提交 `ebf6050e23c66a68442abcf76f1f8298049f68d3`，Windows Python 3.14.5，Lean 4.36.0 + Lake。必須把本輪解壓至單獨資料夾，M27、Moser、RH、BSD 與 `main` 均保持唯讀。

```powershell
# 由你的 AGPM 總倉庫建立獨立工作樹
# 已有同名工作樹時不要強制覆寫，先核對現況
git -C '<WORKSPACE>\AGPM' worktree add -b feat/agpm-m28-formal-kernel-bridge '<WORKSPACE>\AGPM-M28' ebf6050e23c66a68442abcf76f1f8298049f68d3

# 在 ZIP 解壓後的封包根目錄
powershell -NoProfile -ExecutionPolicy Bypass -File .\M28_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM-M28' -FullHistory
```

- `-PythonOnly` 是工程預驗收**降級模式**，不能宣告 M28 Lean Kernel 完成；預設不降級。
- `-FullHistory` 串接已修補 M27 舊版完整歷史模式，預期累計 **4,176 項歷史單元測試**，再加 M28 新測試；務必使用實測數字而非預填 PASS。
- Lean 工具鏈版本錯誤、`lake build`／`lake check` 任一失敗，完整驗收即失敗，必須保存錯誤輸出，不得提交成完整認證。
- 真正通過後，可在**追加檔**保存 `M28_LEAN_KERNEL_RECEIPT.json`、Lean/Lake 版本與日誌，不得改寫本輪原始 `execution_status=MODEL_CONTAINER_PYTHON_ONLY_LEAN_KERNEL_PENDING`。
- 本輪不含 Rocq 真實編譯；Rocq 原稿僅是第二後端的初步對照。
