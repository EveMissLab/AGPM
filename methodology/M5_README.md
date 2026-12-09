# AGPM-M5｜完整離線整合包（M0–M5）

**2026-11-11 · EveMissLab · GPT-6 協作參考實作 · 純標準函式庫 · 不使用 GitHub Actions**

本包是對已在 Windows Python 3.14 與私人 GitHub 功能分支完成驗收的 **AGPM-M4** 的增量擴充；不是新的正典論文倉庫，也不修改既有 `paper/` 12 篇。原正典留在使用者的私人 `kakon77777-commits/AGPM`，本包保留 M0–M5 的可執行參考模組，以便從 ZIP 全新解壓後離線重播。

## M5 新增內容

- `src/eml_t2a/agpm/m5_search.py`：2–6 維有理半開超矩形、全維有理仿射條件與 M4 二維公式/微觀 π 環胞的保守聯合演算。能自動選軸有理二分、合成局部排除證書。搜尋器輸出**候選**證書。
- `src/eml_t2a/agpm/m5_checker.py`：獨立驗證來源域、線性嚴格性、全部子盒覆蓋、M4 證書一致性與符號式 H × identity 搬運；**不依賴** M5 搜尋器或其排名函式。
- `tests/test_agpm_m5.py`：新增 44 項邊界與防篡改測試。
- `scripts/run_agpm_m5.py`、`scripts/verify_agpm_m5_bundle.py`：20 筆固定案例與獨立核對。
- `docs/agpm/AGPM_M5_EXECUTABLE_CONTRACT.md`：數學語義、可靠性義務、保真邊界與跨模組依賴。
- `docs/agpm/AGPM_M5_VALIDATION_REPORT.md`：測試結果與尚未驗證項目。
- 更新 `run_windows_local.bat`、`run_posix_local.sh`、`SHA256_MANIFEST.json` 與檔案雜湊檢查說明。

## 關鍵用例

對有理來源超矩形 `x0∈[0,4), x1∈[0,1), x2∈[0,1)`，π 微胞限制在前兩維，同時要求 `x0 < 2`。無細分時聯合判斷可能是 `UNKNOWN`；採一次自動有理切分後，左支由 π 方向排除、右支由仿射條件排除，兩個子盒完整覆蓋原盒，因此得到 `EMPTY_PROVED`。Checker 不相信搜尋器宣稱，而是重算兩個子盒與原式。

## 本地執行（純離線）

在全新解壓目錄，先校驗未變動的來源 ZIP 檔案：

```bat
python scripts\verify_sha256_manifest.py
run_windows_local.bat
```

POSIX（ZIP 不保證 `.sh` 執行位元）：

```sh
python3 scripts/verify_sha256_manifest.py
sh run_posix_local.sh
```

預期：M0–M5 全部 **186 項單元測試**，M1–M5 逐輪獨立收據重播，M5 **20 筆**。Python 建議 3.10+。執行均不需要 GitHub Actions、token、套件安裝或網路。

## GitHub 整合

遠端私人倉庫仍以 `feat/agpm-m4-joint-constraint-proofs` 為 M5 起點。建議本地 Agent 建立新分支：

```text
feat/agpm-m5-adaptive-hyperbox-search
```

請先核對本地分支及既有 `paper/`，再把 M5 增量檔案與更新腳本複製進去；不要用 ZIP 覆蓋既有 `.git`、`main` 或論文正典，也不要把本環境測試冒充 Windows 本機驗證。使用者本地驗收後再決定何時合併。

## 科學邊界

M5 是**有限維、受限語法、精確有理算術和有限深度搜尋**，不是通用定理證明器。第一、第二維的 π 微環使用 M3 的精確 L1 射影角，而非等角扇區。H 圓盤轉換只作符號式關係搬運，不輸出超越浮點目標座標、不自行指定原生內環微胞。所有 RH／GRH 等未證猜想的數值資料和實際證明任務，仍與 AGPM 通用演算法核心分離。完整條件見 `docs/agpm/AGPM_M5_EXECUTABLE_CONTRACT.md`。
