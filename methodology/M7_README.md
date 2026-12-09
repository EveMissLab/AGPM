# AGPM-M7｜連續實數纖維量詞離線整合包

**日期：** 2026-11-11  
**狀態：** OFFLINE_REFERENCE_VALIDATED；Windows Python 3.14 真機與私人 GitHub 分支整合待使用者端確認  
**原始碼：** UTF-8 Markdown、Python 標準函式庫；不使用 GitHub Actions  
**研究邊界：** M7 只對受限有理仿射連續纖維子語言產生可靠證書；沒有完成任意實數公式量詞消去，更沒有研究或證明 RH／GRH。

## 一、本次相對於 M6 新增

1. `src/eml_t2a/agpm/m7_continuum.py`：M7 連續實數末軸、五種量詞模式、候選仿射選擇、有限二分及兩限制消元的 **candidate producer**。
2. `src/eml_t2a/agpm/m7_checker.py`：不匯入 M7 producer 的獨立判定器，重算精確有理端點、半開邊界是否可取得、M5 來源證書與分段選擇覆蓋。
3. `tests/test_agpm_m7.py`：新增 68 項測試，含真實連續域邏輯、端點、分段函數、2–5 維來源盒、反篡改與定種子有限樣本比對。
4. `scripts/run_agpm_m7.py`、`scripts/verify_agpm_m7_bundle.py`：固定案例產生、完全獨立重播。
5. `docs/agpm/AGPM_M7_EXECUTABLE_CONTRACT.md`：形式語義、紙面定理與限制。
6. `docs/agpm/AGPM_M7_VALIDATION_REPORT.md`、`evidence/AGPM_M7_REFERENCE_REPLAY.json`：測試及受限證書紀錄。

M0～M6 檔案、原測試及舊證據原樣保留。此 ZIP 不含私人 GitHub 的 `.git`、原 `paper/` 正典檔案；只包含可離線整合的源碼／工具包。整合時不得覆蓋你現有倉庫中的 `paper/` 或 `.git`。

## 二、離線執行

Windows Python 3.14：

```bat
python scripts\verify_sha256_manifest.py
run_windows_local.bat
```

POSIX：

```bash
python3 scripts/verify_sha256_manifest.py
sh run_posix_local.sh
```

**順序：** 先檢查 SHA-256，再執行可能重新寫入固定 JSON 證據的 replay scripts。SHA-256 只檢查封包在本地的位元組完整性，不建立供應鏈作者身份或數學定理真值。

## 三、建議 Git 整合（不自動寫入遠端）

本地代理完成驗證後，可從已驗收分支：

`feat/agpm-m6-finite-fiber-quantifiers`

建立隔離分支：

`feat/agpm-m7-continuous-real-fiber`

先核對新分支 HEAD 是否包含你已驗收的 M6 commit `92dd576`，再複製 M7 新增／更新檔案。舊 M0–M6 原樣保留；不直接修改 `main`，不執行 GitHub Actions。若現有 Checkout 與封包內容有差異，請先比較並讓本地代理記錄差異，不要盲目覆蓋。

## 四、規範

本版本主要量詞纖維是 **實數區間** `[a,b)`，不是 M6 的有限點集合；支持的條件是 source-only M5 幾何與有理仿射不等式的合取。`ALL_SOME` 的 `AFFINE_SECTION` 證書聲稱對整個來源胞的每個實數點都存在由有理仿射函數給出的纖維值，並由 Checker 在不遍歷個別點的情況下驗證。

對外保留四種區別：**已證空／已證包含／已有見證／未知**。任何 `UNKNOWN` 都不是反證；任何 finite tests 都不是 Lean 等級的形式驗證。詳細內容請看執行契約。
