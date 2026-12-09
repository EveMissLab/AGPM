# AGPM–M26｜Obligation Propagation & Replayable Proof Core

父版：GitHub `947a6fe66ddb2b4a89751c7fc35e725d54c89c47`（已驗收的 AGPM–M25）。

本版實作**精確的開放假設傳播、假設解除、固定前提 DAG 的唯一依賴閉包抽取與自足的 theorem proof-core export**，並以未修改的 M25 原版 checker 驗證輸入葉節點。

本輪內建 43 張固定圖，含 CLOSED 與 CONDITIONAL。證明核心在完全不讀取原圖的情況下由 `export_checker.py` 再次重播。這不是通用 CAD 或 Lean／Coq 形式化成果；絕不把閉包最小誤認為全域最短證明。

請先閱讀 `M26_DELTA_ONLY/docs/M26_EXECUTABLE_CONTRACT.md` 與正式論文。使用 `M26_DELTA_ONLY/scripts/run_local_validation.ps1` 完整回歸；本包不自動 commit、push、merge。
