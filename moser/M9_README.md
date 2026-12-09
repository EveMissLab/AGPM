# AGPM-M9｜兩連續實數纖維混合量詞：離線增量整合說明

**交付日期：** 2026-11-11  
**建議來源基準：** 本地已驗收之 `feat/agpm-m8-exact-fm-projection`，Commit `787de24`（由使用者回報）  
**建議新分支：** `feat/agpm-m9-two-fiber-mixed-quantifiers`  
**遠端 GitHub：** 本包沒有建立分支、推送或執行任何 GitHub Actions。

## 內容

- `src/eml_t2a/agpm/m9_mixed.py`：雙連續實數纖維 `EE/EA/AE/AA` 逐階精確量詞消元的**不受信任候選生成器**。
- `src/eml_t2a/agpm/m9_checker.py`：重新從來源計算兩階仿射限制、嚴格端點、量詞順序與 M5 來源證書的獨立檢查器。
- `tests/test_agpm_m9.py`：新增 76 項單元測試，包含範圍限制、嚴格端點、反篡改及隨機有限交叉檢查。
- `scripts/run_agpm_m9.py`、`scripts/verify_agpm_m9_bundle.py`：42 筆固定收據的產生與獨立重播。
- `scripts/verify_agpm_m9_delta_manifest.py`：增量 SHA-256 校驗（排除本清單自身）。
- `docs/agpm/AGPM_M9_EXECUTABLE_CONTRACT.md`：數學及演算法範圍契約。
- `docs/agpm/AGPM_M9_VALIDATION_REPORT.md`：本地參考環境測試報告。
- `evidence/AGPM_M9_REFERENCE_REPLAY.json`：固定收據。
- `evidence/AGPM_M9_LOCAL_VALIDATION_SUMMARY.json`：本輪測試範圍及聲明。
- `run_m9_windows_local.bat`、`run_m9_posix_local.sh`：不使用 CI 的本地啟動方式。
- `SHA256_MANIFEST_M9_DELTA.json`：新增檔專用的雜湊清單；不覆蓋 M8 的 `SHA256_MANIFEST_DELTA.json`。

## Windows Python 3.14.5

將 `M9_DELTA_ONLY/` **資料夾內的檔案**按照相對路徑複製到既有 AGPM 工程根目錄，不要把 `M9_DELTA_ONLY/` 這一層變成 Python 套件路徑；先確認檔名沒有與既有檔案衝突。

在新分支的工程根目錄執行：

```bat
python scripts\verify_agpm_m9_delta_manifest.py
run_m9_windows_local.bat
```

POSIX 環境執行：

```sh
sh run_m9_posix_local.sh
```

完整腳本跑全部 M0～M9 測試，但**只重新產生 M9 收據**，不觸碰 M0～M8 的歷史 replay。

## 狀態、界線與驗收

本輪的離線參考程式已能在指定仿射子語言內，精確區分四種兩纖維量詞順序，並產生來源幾何證書。這不表示任意實數、非線性函數或無界量詞的通用判定已完成。

**本地代理驗收後應回報**：新分支及 commit、`sha256` 結果、總單元測試、42 筆 M9 證書重播及 UNKNOWN 數量、是否保持 `main` 和 `paper/` 不變。是否推送遠端由本地端工作流程決定，這個 ZIP 不會自行觸發遠端行動。
