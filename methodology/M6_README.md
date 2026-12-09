# AGPM-M6｜離線完整整合包

**版本**：2026-11-11／M6 有限明示纖維量詞與分段來源見證。  
**上游基線**：AGPM-M5，GitHub 私有倉庫 `kakon77777-commits/AGPM`，分支 `feat/agpm-m5-adaptive-hyperbox-search`。  
**交付狀態**：本工作環境離線測試可重播；遠端 GitHub、Windows 真機、本地完整 Git checkout 尚未由本輪操作。  
**研究範圍**：M0–M5 的幾何與精確有理推導；M6 只處理連續基底盒 × 顯式**有限**量詞集合。絕不宣稱 RH/GRH 證明。

## 新增內容

- `src/eml_t2a/agpm/m6_fibers.py`：有限纖維量詞證書候選產生器；五種量詞順序、分段常值的有理見證選擇。
- `src/eml_t2a/agpm/m6_checker.py`：獨立重建纖維代入與分割，核對 M5 證書；不匯入 M6 producer。
- `tests/test_agpm_m6.py`：60 項新增測試，包括真值範圍、來源同一性、跨維、反篡改與有理樣本。
- `scripts/run_agpm_m6.py`、`scripts/verify_agpm_m6_bundle.py`：28 張確定性 M6 證書的產生及獨立重播。
- `evidence/AGPM_M6_REFERENCE_REPLAY.json`：固定案例與驗證狀態。
- `docs/agpm/AGPM_M6_EXECUTABLE_CONTRACT.md`：數學語義、五種量詞與可靠性證明。
- `docs/agpm/AGPM_M6_VALIDATION_REPORT.md`：回歸結果及限制。
- `evidence/AGPM_M6_LOCAL_VALIDATION_SUMMARY.json`：測試收據及版本識別。
- 更新 Windows/POSIX 離線批次入口；保留全部 M0–M5 檔案作本地重播。

## 一鍵離線驗證（Windows）

```bat
python scripts\verify_sha256_manifest.py
run_windows_local.bat
```

驗證 Windows Python 3.14 由你的本地代理進行。程式使用 Python 標準庫（`fractions.Fraction`），不依賴網路、不使用 GitHub Actions。

POSIX：

```sh
python3 scripts/verify_sha256_manifest.py
sh run_posix_local.sh
```

請**先驗 ZIP 清單，再重播**；重播可能重寫 JSON 檔位元組。

## GitHub 合併指示

1. 確認在最新 `feat/agpm-m5-adaptive-hyperbox-search`，不是 `main`。
2. 從 M5 派生 `feat/agpm-m6-finite-fiber-quantifiers`。
3. 只複製上述 M6 新增檔案，及 README、兩個本地啟動腳本、SHA-256 清單中與 M6 有關的更新；**不要覆蓋 Git 倉庫原有 `paper/`、`main` 或手動修改過的設定**。
4. 於 Windows Python 3.14 直接執行 `run_windows_local.bat`，核對 M0–M6 回歸與全部固定重播。
5. 驗證成功後才推到隔離分支；無需 GitHub Actions、無需 PR。

## 科學性邊界

- M6 `ALL_SOME` 是對**連續的自由座標**、**有限的量詞座標集合**的存在性陳述；不是全部實數 $y$ 的存在性證明。
- 檢查器會重新檢查每個 M5 葉節點，但仍依賴 M5 已定義的來源語義與紙面可靠性，不是完全獨立重新形式化的 Lean 核心。
- 數值 π 界仍遵循 M0，有界內環只有來源上的符號式搬運。
- 對證書錯誤應 `REJECTED`，無法找到證書的合法結果應 `UNKNOWN`。
- 驗證結果不等於各類問題上的性能優勢；若未來比較效率，應計入產生器、驗證器與全部前處理成本。
