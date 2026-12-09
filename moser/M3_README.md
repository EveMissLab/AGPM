# AGPM-M3｜微觀 π 環胞與多中心漣漪交域（離線整合包）

**2026-11-11；AGPM／EveMissLab；M0＋M1＋M2＋M3 全量可重播原始碼。**  
**無 GitHub Actions、無網路要求、不修改私人 AGPM 遠端倉庫。**

這個封包承接使用者在 Windows Python 3.14 上已通過並推至私人倉庫 `feat/agpm-m2-symbolic-bridge`（commit `13a59f0`）的 M2 基線。由該分支開發 M3，保持 `main` 原狀。

## M3 新增

- 以 `Fraction` 表示有理圓心、來源點、微環徑向索引；M0 的有理 π 包絡用於嚴格徑向比較。
- 原生 `CENTER_POINT` 點胞與不含中心點的 `PI_MICRO` 胞，保留中心方向未定義的真實語義。
- 使用**L1 射影方向座標**作精確方位區分；它**不是**等角分割，且此限制被存入每張證書。
- 多中心可回譯的空交規則：同心徑向／角向不交、遠中心分離、內外半徑嵌入排除、**凸權重距離變異數排除**。
- 支援同一有理點對多個微胞的共同見證；點見證不成立**不代表**區域交集為空。
- 全部結論須交由獨立 `m3_checker.py` 重新檢查；無法確定則 `UNKNOWN`。
- 有界內環只保留 `H(來源區域)` 的**符號式**搬運資訊；不偽造超越數目標座標與內環原生微胞地址。

詳見：`docs/agpm/AGPM_M3_EXECUTABLE_CONTRACT.md`。

## Windows 10/11 本地驗證

使用 Python 3.10+（優先使用你已安裝的 Python 3.14），在**完全解壓後的新資料夾**直接執行：

```bat
run_windows_local.bat
```

或分別執行：

```bat
py -3 -m unittest discover -s tests -p test_agpm_m*.py -v
py -3 scripts\run_agpm_m3.py
py -3 scripts\verify_agpm_m3_bundle.py
```

一鍵腳本會連同 M0／M1／M2 一起完成離線測試、產生重播與獨立 checker 驗證，非零退出碼表示失敗。無需 pip 套件、網路或 GitHub Actions。

POSIX：`sh run_posix_local.sh`。

## 私人 GitHub 整合

建議由既有 `feat/agpm-m2-symbolic-bridge` 派生：

```text
feat/agpm-m3-microcell-intersections
```

僅加入 **M3 新增檔案**，不要把整個 ZIP 無差別覆蓋到倉庫或 `main`：

```text
src/eml_t2a/agpm/m3_types.py
src/eml_t2a/agpm/m3_micro.py
src/eml_t2a/agpm/m3_checker.py
tests/test_agpm_m3.py
scripts/run_agpm_m3.py
scripts/verify_agpm_m3_bundle.py
docs/agpm/AGPM_M3_EXECUTABLE_CONTRACT.md
docs/agpm/AGPM_M3_VALIDATION_REPORT.md
evidence/AGPM_M3_REFERENCE_REPLAY.json
```

`README.md`、`run_windows_local.bat`、`run_posix_local.sh` 與 `SHA256_MANIFEST.json` **只供離線封包使用與比對**。若要更新 GitHub 根目錄同名檔案，請本地代理合併新增 M3 指令，而非直接覆蓋遠端既有內容。整合後必須執行完整 AGPM checkout 回歸測試。

## 證據級別與禁用推論

`AGPM-M3` 是有理來源平面上有限可執行的幾何規則檢查器。它**不是** Lean 已驗證定理庫、不是高精度真等角相位引擎，不保證每個無理數邊界都有限可判，更不證明 RH／GRH。所有數學原稿仍採用 UTF-8、`$...$`／`$$...$$` 為唯一 LaTeX delimiter。

**下次需本地核對的項目**：Windows Python 3.14 真機、完整 AGPM 分支整合與離線重播；目前只完成本工作環境的有限測試。
