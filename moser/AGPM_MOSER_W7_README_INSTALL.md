# AGPM × Moser W7 — 八支撐面獨立內移的精確證書

**本版是 add-only delta**，必須疊加在已驗收的 W0–W6 AGPM 工作樹上，不覆寫任何既有 AGPM、W0–W6、M13–M15、RH／GRH 的正典檔案或研究分支。

**上游驗收基準**：W6 Windows 在 `feat/agpm-moser-w6-dyadic-area-threshold` 完成 485 項測試，含 W6 `RECEIPT_SHA256=b6c2e18ebcf17b5e23b46c4c5cbf5d2e30208c598e6c490eb7cba03337b2d643`。本 ZIP 內不含 W6 參考收據，W7 由該收據精確載入完整 W6 winning W5 subcertificate，並核查固定父指紋。W6 並未由這份 ZIP 自動提交 Git。

## W7 的確切改善

- W6：`529834305/134217728`（約 3.94757319）。
- W7：`527387769/134217728`（約 3.92934508）。
- 面積下降：`305817/16777216`，佔 W6 的 `815512/176611435`（約 0.4617549%）。
- 八方向支撐距離獨立內移，格點分母 8192；主案例 335 步，偏移格數 `[56,96,11,46,0,35,0,91]`，不是等比例縮放。
- 保存 W5 的 1,089 條有限字典路徑、既定連續 Cayley 角度胞、嚴格有理包絡與 `SE(2)` 方向群。新 W5 subcertificate 由獨立檢查器全部重播。

**證明界限**：不是世界紀錄、不是全球最小 Moser 常數、不是所有法向及角度的最佳化；Python checker 並非 Lean kernel；對於固定網格的一步停滯，不能提升成連續鄰域的數學極值命題。W3 的解析近似橋接是前提，不在本輪經 Lean 驗證。

## Windows 建議操作

1. 先確認 W6 研究分支已通過你先前回報的 Windows 驗收。建議先提交 W6 的 13 個增量檔案及第 14 個 `AGPM_MOSER_W6_REFERENCE_REPLAY.json`；**排除** M13／M14／M15 未追蹤 ZIP。
2. 從 W6 最新已提交的本地 SHA 建立 `feat/agpm-moser-w7-eight-facet-descent`，不要在 RH-R19／R20 或 `main` 上安裝。
3. 將本 ZIP 解壓，進入解壓資料夾，執行以下 PowerShell 命令：

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w7_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

正式 commit 及 push 由本地驗收者決定；本 ZIP 不執行 Git、網路或更改現有檔案。W7 收據經 Windows 驗收腳本生成，安裝器只新增 manifest 列出的 13 個檔案，**不**把正式參考收據偷塞進增量清單。

## 檔案說明

- `docs/agpm/AGPM_MOSER_W7_FORMAL_SOURCE_2026-11-15.md`：23 個顯示公式區塊、數學定理與證據責任。
- `src/eml_t2a/agpm/moser_w7_{core,prover,checker}.py`：精確八面優化、獨立重播、收據。
- `examples/agpm_moser_w7_facet_descent_cases.json`：完整下降與 24 步預算案例。
- `tests/test_moser_agpm_w7_{core,integration}.py`：38 項核心與 40 項整合/篡改測試。
- `scripts/validate_moser_w7_source.py`：嚴格 UTF-8、canonical `$...$` 與 `$$...$$` 原稿驗證。
- `scripts/run_agpm_moser_w7.py`：產生並檢查證書，寫入 `evidence/AGPM_MOSER_W7_REFERENCE_REPLAY.json`。
- `scripts/verify_agpm_moser_w7.py`：只讀取參考收據，獨立重播與拒絕越權聲稱。
- `scripts/run_moser_w7_windows_validation.ps1`：依序跑 W0–W7 全量回歸及收據核查。
- `evidence/AGPM_MOSER_W7_LOCAL_SMOKE_SUMMARY.json`：交付端 Linux 測試摘要、非 Windows 結論。

## 預期 W7 證書狀態

- `complete_eight_facet_descent`：`CERTIFIED_EIGHT_FACET_GRID_LOCAL_STOP`，只在**受限單格移動鄰域**停下。
- `budget_24_eight_facet_descent`：`CERTIFIED_EIGHT_FACET_BUDGETED_DESCENT`，保留預算不足狀態。

所有實際數值必須由 W7 獨立 checker 在本地來源上重新計算；README 的抄錄值不能替代簽收。
