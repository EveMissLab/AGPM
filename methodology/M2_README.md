# AGPM-M2 離線完整套件（2026-11-11）

**專案**：AGPM — π 環域與無界象限矩陣幾何證明演算。  
**既有遠端倉庫**：<https://github.com/kakon77777-commits/AGPM>（Private）。  
**離線狀態**：M0 + M1 + M2；本交付**不會寫入 GitHub、不會啟動 GitHub Actions**。  
**原稿要求**：UTF-8；數學公式採 `$...$` 與 `$$...$$`。

## 一、M2 完成的功能

1. 以來源平面 `R²` 中的有理格子、M1 公式 $S$ 和主 π 外環 $A_n$ 建立精確聯合條件。
2. 由 M1 來源證書產生 `EMPTY_PROVED`、`FULL_PROVED`、`WITNESS_PROVED` 或保留 `UNKNOWN`。
3. 使用明確的徑向同胚引理，把來源證書**符號式**轉成開圓盤中 `H(Q) ∩ H(S) ∩ B_n` 的等價結論。
4. M2 checker 對原始格子、公式、中心、環號、M1 推理樹與目標搬運欄位逐一重新驗證。
5. 不偷算目標超越數座標、不把外環的微胞號直接等同於內環微胞號、不接納外圓新增邊界作原始見證。

**這不是**黎曼猜想研究結果，也不是完成的通用幾何證明器或正式 Lean 證明。

## 二、Windows 10/11 本地驗證

請將這份 ZIP 完整解壓至**新資料夾**，在該資料夾直接執行：

```bat
run_windows_local.bat
```

執行環境：Python 3.10+（你的 Python 3.14 亦應可使用）、純標準函式庫、無需 pip、無需網路。驗證器依序進行全部 M0／M1／M2 單元測試、M0／M1／M2 重播及獨立來源證書檢查。若任何步驟失敗，批次檔會以非零退出碼停止。

命令列可分開執行：

```bat
py -3 -m unittest discover -s tests -p test_agpm_m*.py -v
py -3 scripts\run_agpm_m2.py
py -3 scripts\verify_agpm_m2_bundle.py
```

## 三、私人 GitHub AGPM 的整合方式

你已經建立：

- `main`：AGPM 12 篇正典 + M0（commit `a284263`）。
- `feat/agpm-m1-proof-domain`：M1（commit `16168cc`）。

**請不要把整個 ZIP 無差別覆蓋到 `main`。** 建議由 `feat/agpm-m1-proof-domain` 派生新的本地分支 `feat/agpm-m2-symbolic-bridge`，只複製下列 **M2 新增檔案**：

```text
src/eml_t2a/agpm/m2_bridge.py
src/eml_t2a/agpm/m2_checker.py
tests/test_agpm_m2.py
scripts/run_agpm_m2.py
scripts/verify_agpm_m2_bundle.py
docs/agpm/AGPM_M2_EXECUTABLE_CONTRACT.md
docs/agpm/AGPM_M2_VALIDATION_REPORT.md
evidence/AGPM_M2_REFERENCE_REPLAY.json
```

`README.md`、`run_windows_local.bat`、`run_posix_local.sh` 與 `SHA256_MANIFEST.json` 可作為本離線套件的附件，不應直接取代遠端既有根目錄的同名檔案；要更新倉庫批次腳本請手動合併新增 M2 的三條指令。**M1 的三個 Python 模組需已在同一 branch 中。**

合併後仍需在整個既有 AGPM checkout 跑回歸測試；如有其他既有模組，也需一起執行其原先測試。只有倉庫所有者／本地代理決定是否推播或合併。本套件不會替你提交 PR。

## 四、文件位置與限制

詳細定理、證明責任、源／目標推理語義及反例：`docs/agpm/AGPM_M2_EXECUTABLE_CONTRACT.md`。

本版 `0 ≤ shell ≤ 256`、`0 ≤ grid_level ≤ 40`、有限大小格號，這是**執行資源預算**，不改變 AGPM 在數學上有無界環系的設定。只處理 2D 來源和符號內環，尚未提供高維投影保真判定、精確目標微胞索引、可遷移的 Lean theorem、RH 零點矩陣或實際速度優勢量測。

**現階段的驗收層級**：受限來源集合與跨表示規則在本環境的離線測試通過；Windows 3.14 真機與 GitHub AGPM 完整 checkout **仍需你的本地代理核對**。
