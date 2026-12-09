# AGPM-M1 離線整合與驗證包（2026-11-11）

**用途**：將已完成的 AGPM 12 篇幾何代數證明方法論，轉換成第一個可操作的**條件域／有限證書演算實驗切片**。這是 `EML-T2A` 的新增候選模組，不是黎曼猜想或廣義黎曼猜想的研究結果，更不是其證明。

**指定 GitHub 專案**：`kakon77777-commits/EveMissLab-Theory-to-Algorithm`（私人；此包不修改遠端）。

**狀態**：`LOCAL_REFERENCE_TESTED / LIMITED_CERTIFICATE_CHECKER / NO_GLOBAL_PROOF / NOT_LEAN_VERIFIED`。

## 這包做了什麼

- 保留 **M0** 原始 `core.py` 和十項測試（檔案位元組不變），支援半開格、π 認證有理界、內外環定位。
- 新增 **M1**：受限公式語言（實數半開座標帶、有理仿射嚴格／非嚴格不等式、π 外環與內環、`AND / OR / NOT`）。
- 新增受限幾何證書：`EMPTY_PROVED / FULL_PROVED / WITNESS_PROVED / UNKNOWN`。真值範圍只限於所附的**原始語義**，不會外推未記錄的來源集合。
- 建立有限半開胞切分的全胞排除／包含證明樹；加上幾個可確認的原生規則（例如同座標互斥半開帶，以及 `P∧¬P` / `P∨¬P`）。
- 小型獨立 Python 規則檢查器，不採信產生器聲稱的證書狀態，重新核查公式、格子、π 有理包絡、見證與每一步規則。
- 測試包含反篡改、邊界、半開格、來源見證、漸進 π 界、條件碰撞及不完整分割等負向案例。

## 一鍵 Windows 本地驗證

將 ZIP **完整解壓至一個新目錄**（不要先覆蓋既有 T2A 專案），在該目錄雙擊 `run_windows_local.bat`，或開啟終端執行：

```bat
run_windows_local.bat
```

使用 `py -3` 或 `python`（Python **3.10+**、無需 `pip install`，只用標準函式庫）；依序執行全部單元測試、重建 M1 證據並獨立核對。若失敗則回報非零退出碼並印出具體失敗位置。**不呼叫 GitHub Actions 或網路。**

其他系統可執行：

```bash
python -m unittest discover -s tests -p 'test_agpm_m*.py' -v
python scripts/run_agpm_m1.py
python scripts/verify_agpm_m1_bundle.py
```

## 手動整合進私人倉庫

1. 先從私人 GitHub 專案在本地建立自己的新分支，建議 `feat/agpm-m1-proof-domain`。不在 `main` 直接覆蓋。
2. 此包以**倉庫根目錄**為基準編排，`src/eml_t2a/agpm/`、`tests/`、`scripts/`、`docs/agpm/`、`evidence/` 的路徑已對齊原本 EML-T2A 的版面。
3. 若 M0 尚未整合，可把整包中的相應子目錄檔案逐項加入。若 M0 已整合，**只複製下方「M1 新增檔案」**，原 M0 模組不要覆蓋；若原 M0 已由其他代理修改，先比對差異。
4. 在倉庫本地執行同樣的單元測試、證據重播與驗證器。檢查原有 PNP/TCGCT 測試沒有回歸後，再由倉庫所有者決定是否提交。

**M1 新增檔案（僅需這些，且需保留 M0 模組）：**

```text
src/eml_t2a/agpm/m1_formula.py
src/eml_t2a/agpm/m1_prover.py
src/eml_t2a/agpm/m1_checker.py
tests/test_agpm_m1.py
scripts/run_agpm_m1.py
scripts/verify_agpm_m1_bundle.py
docs/agpm/AGPM_M1_EXECUTABLE_CONTRACT.md
evidence/AGPM_M1_REFERENCE_REPLAY.json
```

此外可將根目錄 `README.md`、`run_windows_local.bat`、`run_posix_local.sh`、`SHA256_MANIFEST.json` 作為**獨立整合附件**保存；不要覆蓋原倉庫的 `README.md`。

## 為什麼要保留 `UNKNOWN`

這個 M1 系統只會在可檢查規則滿足時發出肯定證書。碰到邊界、資料不足、精度不足或缺乏全域證明時，會回覆 `UNKNOWN`。這不是「不可判定性」的數學定理，只是本次有限證書搜尋尚無結論。

## 尚未完成，需本地端進一步驗證

- **GitHub 私有倉庫真實整合**：本包未在完整 `EML-T2A` checkout 上測試其既有 PNP/TCGCT/TCGQT 依賴，也未提交遠端。
- **Windows 10/11 Python 3.10+**：本包在本次執行環境可跑，但尚未在使用者 Windows 本地端實際驗證。
- **形式化機械證明**：未使用 Lean / Coq / Isabelle；Python checker 雖獨立重驗規則，不能替代可信定理證明器。
- **性能和規模**：尚未執行實際硬體效能基準；任意公式量詞、超越函數、非單射來源映射、高維壓縮的完整語義，均未實作。
- **黎曼猜想應用**：完全未包含 ζ 零點矩陣或 RH 數值資料，避免在工具驗收之前將方法與猜想結論耦合。

**來源邊界**：原 12 篇 AGPM 的 canonical Markdown 原稿不被本模組修改。此 ZIP 的 `docs/agpm` 僅為工程化契約。
