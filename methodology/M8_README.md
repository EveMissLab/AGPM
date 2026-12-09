# AGPM-M8｜精確 Fourier–Motzkin 投影（離線整合）

**日期：** 2026-11-11　**狀態：** `OFFLINE_REFERENCE_TESTED`  
**基準：** 由 M7 的離線參考封包展開，M0～M7 的程式與測試未自行改寫；僅新增 M8 並延伸離線啟動腳本。  
**交付方式：** 單一 ZIP，內含完整參考樹及 `M8_DELTA_ONLY/` 新增檔。沒有 GitHub Actions，也沒有修改任何 Git 遠端。

M8 對一個有理端點半開**連續實數**纖維，將有限仿射不等式透過 Fourier–Motzkin 消元變成來源座標的精確限制。支援 `PROJECT`（等價化簡）、`ALL_SOME`（全來源都有合法纖維值）與 `NO_PAIR`（全域不存在配對），證據不足時保留 `UNKNOWN`。

## 使用者本地環境的重點

目前你已在本地 `feat/agpm-m7-continuous-real-fiber` 提交 **`7ad4b57`**，**尚未推送 GitHub 遠端**。請從這個**本地**提交再派生新分支：

```text
feat/agpm-m8-exact-fm-projection
```

**不要以私人遠端的 M6 分支重建 M8，也不要覆蓋 `main`。** 更重要的是，本封包 M0～M7 是之前的離線參考版本，而你本地已驗收的 M7 工作樹可能有差異。因此，建議本地代理優先複製 ZIP 中 `M8_DELTA_ONLY/` 的新增檔案，保留本地現有的 M0～M7 原始碼、`paper/`、`.git/` 與舊的重播證據。

**本地增量驗證：** 將 `M8_DELTA_ONLY/` 下的新檔複製進現有 M7 checkout 的對應路徑後：

```bat
python scripts\verify_agpm_m8_delta_manifest.py
run_m8_windows_local.bat
```

這個 M8 增量腳本會執行**現有本地倉庫的完整單元測試**、產生並重新驗證 M8 的 30 筆證書；它不會重寫本地 M0～M7 的固定證據，也不會執行 GitHub Actions。若需重跑 M0～M7 的重播流程，使用你原本已驗收的本地 `run_windows_local.bat`，再與 M8 增量結果交叉核對。

**獨立全量封包驗證：** 解壓 `AGPM_T2A_M8_Offline_2026-11-11/` 的完整參考樹後，先執行

```bat
python scripts\verify_sha256_manifest.py
run_windows_local.bat
```

對應 POSIX 流程為 `python3 scripts/verify_sha256_manifest.py` 與 `sh run_posix_local.sh`。請在**執行會重寫 JSON 的重播之前**檢查 SHA-256。全量參考樹在本環境共 375 項單元測試、M8 30 筆獨立重播通過；Windows 3.14 真機及私人 checkout 相容性仍待本地驗收。

## M8 新增檔案

- `src/eml_t2a/agpm/m8_elimination.py`：不受信任的 FM 投影與有限覆蓋證書生成器。
- `src/eml_t2a/agpm/m8_checker.py`：獨立重新推導來源上下界、嚴格性、M5 證書及每次分裂覆蓋。
- `tests/test_agpm_m8.py`：61 項單元測試，附定種子有限實數有理取樣回歸。
- `scripts/run_agpm_m8.py`、`scripts/verify_agpm_m8_bundle.py`：30 筆固定案例重播與獨立驗證。
- `scripts/verify_agpm_m8_delta_manifest.py`：只核對 M8 新增檔案的 SHA-256；不會對已存在的 M0～M7 舊檔做危險的覆寫。
- `docs/agpm/AGPM_M8_EXECUTABLE_CONTRACT.md`：定理、演算型別及限制。
- `docs/agpm/AGPM_M8_VALIDATION_REPORT.md`：測試和未完成證明義務。
- `evidence/AGPM_M8_REFERENCE_REPLAY.json`：完整可重播證書。
- `run_m8_windows_local.bat`、`run_m8_posix_local.sh`：**增量**本地驗收，不更動舊重播資料。

**注意：** 這不是 RH／GRH 的任何證明。本版只使用有理仿射與來源二維 $\pi$ 微觀環域的受限形式語義；多連續纖維、超越函數及無界領域尚不支援。
