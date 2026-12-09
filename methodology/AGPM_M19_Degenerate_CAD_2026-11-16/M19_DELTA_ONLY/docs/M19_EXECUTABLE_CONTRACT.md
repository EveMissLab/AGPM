# AGPM–M19｜退化二次纖維證書可執行契約

**版本：** 2026-11-16，v1.0。**父版：** AGPM–M18 `9c428d4c0c105c6987249c711b0d3b6c851d116c`。

## 可接受來源與證明限制

使用**未修改的 M18 原始 source schema**：`agpm-m18-quadratic-fiber-source-v1`；原子為 $b(x)+a(x)y+c(x)y^2$，其中 $a,b,c$ 的 x 次數最多 3，原子最多 5。接受 `all`、`any`、`not` 布林公式及單一 `EXISTS`／`FORALL`。x/y 定義域為允許無界的有理端點區間，必須保持開閉端點的精確語義。全部係數均用 canonical `Fraction` 字串，不得暗中轉浮點。

本版沿用上游資源上限：投影因子最多 80、其總次數最多 42、平方自由臨界多項式次數最多 30、x 臨界根最多 16、單一基底截面上 y 互異根組最多 16、二維胞最多 850。超出預算回傳 `UNKNOWN`；來源結構無效則 `REJECTED_SOURCE`，並且不得宣告全域真值。

## 退化證書

- `repeated_discriminants`：x 係數原生二次且 $a^2-4bc$ 恆為零時，提出 $4c(b+ay+cy^2)=(2cy+a)^2$ 的一次因子候選。
- `shared_resultants`：兩份泛型對 y 正次數原子之結果式恆零時，提交三個係數二乘二子式全部為零，或合法共同一次因子。對二次—二次非比例分支，因子為 $L=(fa-ce)y+(fb-cd)$；需對兩式重算消去餘數為零。
- `projection_factors`：逐項保留非恆定原始係數、非零判別式、非零結果式，以及因共有線性根而需加入的次結果式係數。
- `x_root_intervals`：有理端點、互不重疊、各含一個不同實根，總數必須等於平方自由基底多項式的 Sturm 全實根數。
- `x_cells`：交替的開基底區域與代數根截面。每個都要完整記錄互異 y 根組、互補開胞、原始來源布林真值與定義域判定；零化式在整條 y 纖維上的符號須始終為零。

## 獨立檢查器

`src/agpm_m19/independent_checker.py` 不匯入 M19 producer，重算所有退化恆等式、根數、符號胞和量詞。低層的 `agpm_m18` 完整原碼只作**Byte-identical** 封存依賴，對應原始 SHA-256 與 GitHub M18 祖先鏈需在本地模式重核；它不代表已完成 Lean／Coq 機械形式化。

正式 receipt：`agpm-m19-degenerate-quadratic-cad-receipt-v1`。最終全域 `truth` 必須是 Python `bool` 而非整數；改動真值、root count、退化類型、來源、胞符號、開閉邊界或證明地位必須拒絕。

## 驗收與歷史分支隔離

僅新增 `M19_DELTA_ONLY` 內容。依序跑 171 項新測試、69 份固定來源證書獨立重播、M18 原 38 份 Checker 與三份舊 UNKNOWN 橋接、位元組決定性及對抗壓力、上游來源 SHA-256、正式論文 UTF-8／SHA-256。`-FullHistory` 額外重跑 M18、M17、M16、M15、M14、M13 及 M0～M12 的原始測試與主要 Checker：歷史數為 1,866 項，預期連同 M19 新測試為 **2,037** 項，不應把腳本內的非 `unittest` 收據另加到單元測試數。

`RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`；來源中任一個布林欄位偽造證明地位即拒絕。
