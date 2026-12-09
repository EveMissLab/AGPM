# AGPM–M28 可執行契約（v1.0）

日期：2026-11-18。**唯一正式父版：** M27 Windows 修補後 GitHub 提交 `ebf6050e23c66a68442abcf76f1f8298049f68d3`；不能使用未修補的原始 M27 ZIP 當作已驗收父正典。

## 1. 輸入與輸出

- 輸入：AGPM–M26 的原始 `agpm-m26-theorem-proof-core-export-v1` 證書，且須交由 byte-pinned M26 原版 `audit_export` 逐項核對；已支援的 M27 組合來源可附帶重播，但不改寫 M27 語義。
- 中介表示：`agpm-m28-formal-ir-v1`，含原生葉 `M25_NATIVE`、嚴格來源標記、圖根與條件帳本、來源出口 SHA，以及完整節點規則／前提／聲稱。
- 導出：由一套不可信的 Python 程式輸出 Lean 4.36.0 的 `theorem` 與 `#print axioms`。輸入中的所有 M25 原生葉被輸出為**明示的定理參數**，不能因 Python 聲稱 `CLOSED` 而消失。
- 本輪的 `Atom : SourceLiteral → Prop` **未**與 M13／M15／M22 的實際實數或半代數命題語義等同；原子文字標籤沒有數學蘊涵效力。

## 2. 八條原生推論規則

`M25_NATIVE`、`ASSUME_LITERAL`、`ALIAS`、`AND_INTRO`、`AND_ELIM`、`IMPLIES_INTRO`、`MODUS_PONENS`、`CONCORDANCE`。

AGPM M26 原版核對圖節點有效性與假設狀態；Lean 發行原稿表達相同的命題邏輯規則。M25 原生葉未實作來源語義橋，故相關定理只可解讀為**在原生葉作為前提下的條件命題**。`CLOSED` 只指 M26 DAG 的局部假設帳本已清空，不指外部原生葉已形式化。

## 3. 可信基礎

Python `src/agpm_m28/formal_ir.py`、`lean_emitter.py` 皆不可信。獨立 `independent_checker.py` 不匯入上述兩者，重播 M26 原版 `audit_export`，逐欄重建 IR。其驗收仍只等同 `PY_CHECKED`，不能代替 Lean Kernel。

Lean 正式核對需 `lake build` **及** `lake check`，並審計 `#print axioms`。本環境不含 Lean／Rocq 工具鏈，所以正式收據中的 `lean_kernel_passed=false`、`rocq_kernel_passed=false`；不能宣稱已於本環境執行核心核驗。

## 4. 上游釘選

封存的 M27 vendor 43 筆 Python 原始碼，另釘選 GitHub 最新修補 `test_m27.py` 的長度 8,241 與 SHA-256 `f84932c6e4f2fdd1830982aae0446e033a8bad4bfe9b83a5b118a367b24bb72a`；M27 正典 commit `ebf6050e` 必須在工作樹祖先鏈中。原有的 M26 39 筆可信 vendor 引用清單另以原始 UTF-8 位元組複本封存。

## 5. 證書及測試限制

13 份真實 M26 最小核心、3 份真實 M27 配對，測試純命題邏輯與來源重播；沒有宣告來源數學定理。偽造 IR 即使重算外層 SHA 也必須被拒絕。LEAN source 的文字禁用清單檢查**不是** Lean 編譯器；不能因文本中沒有 `sorry` 就宣稱 kernel accepted。

## 6. 本地完整驗收

1. 由 GitHub 修補後 M27 `ebf6050e` 建立獨立 worktree。
2. 解壓 M28 完整 ZIP，進入封包根目錄。
3. 安裝官方 Lean 4.36.0，`lean --version` 與 `lake` 必須可用。Mathlib 此輪非必需。
4. 執行 `M28_DELTA_ONLY/scripts/run_local_validation.ps1 -RepoRoot <repo-root> -FullHistory`：包含新的 Python 測試、M27 原版 `-FullHistory`（歷史預期 4,176 項）與強制 Lean 核心驗收。
5. 若 Lean 缺失／編譯失敗則完整模式失敗，僅可單獨使用 `-PythonOnly` 記錄預驗收。不可將 Python PASS 假稱為 Lean 通過。

**明確未完成：** `GENERAL_CAD=false`、`GENERAL_QE=false`、`M25_NUMERICAL_LEAN=false`、`ROCQ_KERNEL=false`、`LEAN_KERNEL_PRELOCAL=false`、`RH=false`、`GRH=false`、`BSD=false`。
