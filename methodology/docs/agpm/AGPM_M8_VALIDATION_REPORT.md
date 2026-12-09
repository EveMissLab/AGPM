# AGPM-M8｜離線驗證報告與局部可靠性證據

**日期：** 2026-11-11  
**正式原始碼：** UTF-8 Markdown  
**程式：** Python 標準函式庫、`fractions.Fraction`  
**驗證層級：** 本執行環境的有限單元測試、定種子語義回歸、固定證書的獨立重播；非 Lean／Coq 證明。

## 驗證範圍

本報告涵蓋自 AGPM-M7 離線包展開的 M0～M8 完整參考樹。M8 新增單一連續實數纖維的有限 Fourier–Motzkin 精確投影，以及 `PROJECT`、`ALL_SOME`、`NO_PAIR` 三類型別化證書。

M8 的 `PROJECT` 僅得到逐點存在量詞的精確消元等價式，不據此宣告某個來源點是否真有解。`ALL_SOME` 需要 M5 `FULL` 和全部投影式的整域證明；`NO_PAIR` 需要精確投影行整胞否決、M5 幾何空域或合法子盒覆蓋。所有未完成證明的查詢保留 `UNKNOWN`。

## 實測結果（本環境）

| 項目 | 結果 | 備註 |
|---|---:|---|
| M0～M7 舊測試 | 314／314 | 原有測試保持不變 |
| M8 新測試 | 61／61 | 半開端點、精確投影、來源分割、防篡改、高維來源 |
| **總單元測試** | **375／375** | `unittest discover` |
| M8 固定證書 | 30／30 | producer 生成後由不匯入 producer 的 checker 重新核算 |
| M8 精確投影等價證書 | 8 | 只證明逐點消元等價，不證明解域非空 |
| M8 全來源存在證書 | 7 | M5 來源 FULL ＋全部投影條件全域成立 |
| M8 全域不存在證書 | 9 | 投影行排除、幾何排除或分段覆蓋 |
| M8 `UNKNOWN` | 6 | 資訊不足或切分預算不足時誠實保留 |
| 定種子投影語義回歸 | 350 組條件族、1,400 個來源點 | 以獨立的上下界數值邏輯核對真實可行性；僅為有限測試 |
| GitHub Actions | 0 | 沒有使用 |
| 私人遠端修改 | 0 | 沒有修改遠端分支與 `main` |
| Windows Python 3.14 | 待使用者本地重播 | 本環境測試不能替代 Windows 真機驗收 |
| Lean / Coq | 未執行 | 不宣稱形式化證明 |

## 核心案例核對

1. **封閉共同端點有效。** $y\ge0$ 與 $y\le0$ 在 $[0,1)$ 有合法的 $y=0$。消元時兩個非嚴格界導出 $0\le0$。
2. **嚴格共同端點無效。** $y>0$ 與 $y\le0$ 導出 $0<0$，受限證書正確判空。
3. **纖維被排除的上端點不能作見證。** $y\ge1$ 在 $[0,1)$ 無解，因 $y<1$ 是硬性上界。
4. **來源依賴的可行性。** 若上下界含來源座標，投影式仍是有理仿射條件；只有當整個來源胞都通過投影及 M5 幾何檢查，才能升格為 `ALL_SOME`。
5. **分段矛盾。** 在 $x_1\in[1,2)$、$y\in[0,2)$、$y\ge x_1-1$、$y\ge2-x_1$、$y<1/2$ 的案例中，深度 0 因沒有單條投影行能否決整個來源域而回報 `UNKNOWN`；深度 1 以切點 $3/2$ 完成左右兩胞獨立排除。
6. **來源幾何保護。** 當來源胞根本不落入所指定的微觀 $\pi$ 環域時，只有 M5 的 `EMPTY` 證書才能把來源幾何判為空；不能把某張圖上的空白當作原因。
7. **對稱來源比較與高維測試。** 在 2～5 維來源盒上檢查有理仿射限制，全部仍使用同一個末軸連續實數纖維，不偷增第二個無界量詞。
8. **反篡改。** 修改投影偏移量、刪除比較行、放寬 `<`、變更來源溯源、偽造 M5 結論、漏掉分裂右子胞、加入原生內環索引或偽稱 RH／Lean 已證均會遭拒絕。

## 獨立性與剩餘風險

- Producer 與 Checker 分開；Checker 不引用 `m8_elimination.py`，而是重新演算所有投影係數及嚴格性。
- Checker **仍沿用 M7 的來源 parser 與 M5 Checker**；這是明示的上游信任根，不是完全獨立於所有共同程式碼的形式公理驗證。
- Fourier–Motzkin 消元對單一纖維的一組有理仿射條件的精確性已提供完整紙面證明；Python 測試只補充實作一致性證據。
- 有界範圍內的成功不外推為一般數學可判定性、無界量詞結論或 RH／GRH 的任何進展。
- 程式能產生精確存在性證書，不代表已產生明確的可計算 Skolem 選擇函數；兩者工作義務不同。
- 私人本地 AGPM M7 分支的工作樹並未由本環境掛載；此報告所稱「M0～M7 回歸通過」，指目前 ZIP 所含的 M7 參考樹。使用者報告的本地 M7 commit `7ad4b57` 及其既有模組差異，仍應由本地代理在整合 M8 時檢查。

## 正式驗收狀態

```text
M8_SOURCE_ADAPTER = READY_FOR_LOCAL_WINDOWS_REPLAY
M8_EXACT_SINGLE_FIBER_FM = CODE_IMPLEMENTED_AND_FINITE_TESTED
M8_INDEPENDENT_RULE_CHECKER = CODE_IMPLEMENTED_AND_FINITE_TESTED
M8_PRODUCER_UNTRUSTED = TRUE
M8_ALL_SOURCE_EXISTENCE = REQUIRES_M5_FULL_AND_ALL_DERIVED_ROWS
M8_GLOBAL_NONEXISTENCE = REQUIRES_SOUND_SOURCE_COVER
M8_GENERAL_NONLINEAR_REAL_QE = NOT_CLAIMED
M8_RH_GRH_APPLICATION = NOT_STARTED
M8_LEAN_COQ_FORMALIZATION = NOT_RUN
M8_GITHUB_ACTIONS = NOT_USED
M8_MAIN_BRANCH_MODIFIED = FALSE
```
