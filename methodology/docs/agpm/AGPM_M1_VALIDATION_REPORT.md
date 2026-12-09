# AGPM-M1｜離線驗證與待本地端核對清單

**日期**：2026-11-11  
**目標**：EML-T2A 私有倉庫的 AGPM 新增演算法模組（不操作 GitHub Actions）  
**環境**：本次 ChatGPT 隔離 Python 執行環境（非使用者 Windows 真機）  
**結論級別**：`EXECUTABLE_REFERENCE_TESTED`；非定理證明器機械驗證，非 RH／GRH 結果。

## 已執行

- `python -m unittest discover -s tests -p 'test_agpm_m*.py' -v`：**28 / 28 項通過**（原 M0 10 項，新增 M1 18 項）。
- `python scripts/run_agpm_m1.py`：**12 / 12 個離線示例產生證書並完成自動檢查**；包含 `UNKNOWN` 的實驗項目只回覆 `UNRESOLVED_ONLY`。
- `python scripts/verify_agpm_m1_bundle.py`：**12 / 12 個 JSON 示例重新讀取與核對**。
- M1 隨機受限輸入：單元測試內包含固定亂數種子的 **240 組**混合布林公式、格網及 π 環域案件；只對有肯定證書的案例執行每格 16 個有理採樣點的**附加一致性檢查**，不能視為全實數形式證明。
- 測試負控制：錯誤 witness、錯誤切分點、錯誤 claim、非法來源型別、非法 JSON 有理數表示、半開端點與同格假交集。
- M0 `core.py` 完整照拷自前一版，未引入對既有 PNP／TCGCT 專案的新依賴。

## 尚未驗證；需要使用者本地端的部分

- [ ] Windows 10/11 + Python 3.10 或以上可執行 `run_windows_local.bat`。
- [ ] 將**新增** M1 檔案整合到私人 `EveMissLab-Theory-to-Algorithm` 完整 checkout 的**新分支**；核對沒有與既有原 M0 版本衝突。
- [ ] 在完整倉庫中運行既有 PNP 測試，確認沒有交叉相依或路徑衝突。
- [ ] 由另一位程式碼審閱者獨立審核 Machin π 界、半開線性極值與有限證書檢查器的數學正確性。
- [ ] 若要宣告形式化驗證，需用 Lean／Coq／Isabelle 等另建相應定理與檢查器定義；本版沒有做到。
- [ ] 如進行性能優化，需針對對照算法記錄記憶體、CPU、證書生成／檢查成本與版本，不能以本包 28 個單元測試直接主張速度提升。

## 一鍵復測

Windows：雙擊 `run_windows_local.bat`。  
Linux/macOS：`sh run_posix_local.sh`。

預期輸出最後含 `OK` 及 `ACCEPTED 12 case records`。若有任何一項失敗，保留完整錯誤輸出與 Python 版本；此包未配置任何 GitHub Actions 工作流程。

## 工程驗收判定

- `M1_SOURCE_AND_ENCODING`: **PASS（限定恆等來源）**。
- `M1_CERTIFICATE_CHECKER`: **REFERENCE PASS（需獨立程式／數學審核）**。
- `M1_WITNESS_AND_CELL`: **FINITE TEST PASS**。
- `M1_CROSS_REPO_INTEGRATION`: **NOT_RUN**。
- `M1_WINDOWS_LOCAL`: **NOT_RUN**。
- `M1_FORMAL_PROOF_KERNEL`: **NOT_RUN**。
- `M1_RH_APPLICATION`: **NOT_STARTED**。

**最重要的邊界**：局部證書可靠性不等於無界全域定理；有限測試不等於機械形式證明；有幾何地址不等於原始數學對象有共同見證。
