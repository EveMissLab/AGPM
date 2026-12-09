# AGPM-M12：離線增量整合說明（只增加，不覆蓋）

本封包基準：AGPM-M11，Windows 已由本地代理在 `feat/agpm-m11-budgeted-plan-selection`、commit `06cc703` 驗收。**本文檔不聲稱 M11 已推送 GitHub 遠端**。

本封包有 `M12_DELTA_ONLY/` 與 `FULL_REFERENCE_M0_M12/` 兩個平行目錄。後者只供離線整包重播；本地正式倉庫**必須優先採用增量目錄**，不可用完整參考樹覆蓋本地 M0～M11、`paper/` 或舊證據。

建議在 M11 已驗收本地提交 `06cc703` 派生：`feat/agpm-m12-cross-strategy-cost-audit`。

## 本地整合（Windows Python 3.14.5）

請將 `M12_DELTA_ONLY/` 之 15 個檔案，依其相對路徑追加至 M11 根目錄（其中 1 個是 SHA-256 清單，計算雜湊的檔案為其餘 14 個），不修改任何舊檔。先以 Git 工作樹核對新增檔清單，再執行：

```bat
python scripts\verify_agpm_m12_delta_manifest.py
run_m12_windows_local.bat
python scripts\profile_agpm_m12.py --repetitions 7 --out local_reports\agpm_m12_profile.json
```

最後一條是**額外的實機觀測**，建議於相同硬體上重播，但它不是證書判定必要條件，也不應加入 canonical source 雜湊。

## 完整參考樹（不是 Git 覆蓋包）

在 `FULL_REFERENCE_M0_M12/` 內可執行：

```bat
run_m12_windows_local.bat
```

POSIX 端可執行 `sh run_m12_posix_local.sh`。

## 輸出與界線

M12 不實作新的幾何數學公理，也不改變 M10、M11 的 FM 消元結果。它追加一份可重播三策略成本帳本與一個獨立核查器；實測結果必須分開保管。正式數學原稿仍是 `paper/` 下的十二篇，未經本包覆寫。

`AGPM_M12_REFERENCE_REPLAY.json` 的 SHA-256 穩定性是資料版本檢查，不代表黎曼猜想已被證明。M12 不使用 GitHub Actions、不要求網路，也不更動 `main`。
