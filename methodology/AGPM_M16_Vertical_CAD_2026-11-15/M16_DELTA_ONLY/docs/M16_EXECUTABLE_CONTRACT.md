# AGPM–M16｜二維垂直仿射 CAD 與完整實數量詞證書：可執行契約

**日期：** 2026-11-15  
**上游釘選：** `feat/agpm-m15-sturm-univariate-quantifier`，`cc696fda121b3dd6aa5a0e0fcb7b703eebb1908c`。  
**執行語義：** 精確 `fractions.Fraction`；Python 標準函式庫；不使用浮點近似作證明。  
**完成地位：** 受限二維符號不變胞分解（CAD 子系統）；不是完整 Collins CAD，也不是一般二元多項式量詞消去。

## 1. 來源型別

```json
{
  "schema": "agpm-m16-vertical-affine-source-v1",
  "source_id": "PARABOLA_EXISTS",
  "variables": ["x", "y"],
  "domain": {
    "x": {"lower": null, "upper": null, "lower_closed": false, "upper_closed": false},
    "y": {"lower": null, "upper": null, "lower_closed": false, "upper_closed": false}
  },
  "atoms": [
    {"a": ["1"], "b": ["0", "0", "-1"], "relation": "="}
  ],
  "formula": {"atom": 0},
  "quantifier": "EXISTS"
}
```

每個原子是 $a(x)y+b(x)\mathrel{\triangleleft}0$，`a`、`b` 為依次數升冪排列的有理係數，最高三次；關係符號為 `<`, `<=`, `=`, `!=`, `>=`, `>`。一式最多六個原子、布林 AST 含 `all`、`any`、`not`。`EXISTS`／`FORALL` 作用於**完整兩實數座標來源盒**（各軸可無界，有限端點可開／閉）。拒絕多重交替量詞及任何 $y^2$ 或更高次項。

## 2. 投影族

擴充原子族加入兩軸區間的非空邊界條件。對每個 $f_i(x,y)=a_i(x)y+b_i(x)$，依序納入：

- 非零 $a_i(x)$ 的非恆定因子（用於保證無垂直次數下降）。
- 只有當 $a_i\equiv0$ 時，才需納入 $b_i(x)$ 的非恆定因子（整條垂直纖維常號）。
- 全部不恆為零的**形式一次係數行列式** $R_{ij}(x)=a_i(x)b_j(x)-a_j(x)b_i(x)$（兩曲線交叉）。在兩個 $a_i,a_j$ 都不是零多項式時，它等於以 $y$ 為變數的通常一次多項式結果式；若原子對 $y$ 恆為常數，不能把這個形式行列式誤稱為降次後的標準結果式。
- 上述各因子本身已包括有理 $x$ 端點，$y$ 端點透過與各曲線的結果式加入臨界值。

所有非恆定投影因子先首一化、去重，乘積平方自由化後得到 $P(x)$。空族對應 $P=1$。此投影族**只針對垂直仿射語言**充分；對 $y^2$、一般判別式與高次 leading coefficient 的完整 CAD 不充分。

## 3. 關鍵 $x$ 截面與全根計數

以標準 Sturm 鏈和 Cauchy 根界 $B$ 核對 $P$ 的**全部不同實根數**。本輪只允許全部臨界根是可精確找到的**有理數**。若有無理臨界根、候選搜尋逾越預算或原始投影次數超過 27，生產器回傳 `UNKNOWN`，不產生全域量詞證書。這不是命題為假的意思。

獨立 Checker 不信任生產器的根數或根清單，而是重建 $P$、Sturm 序列、$B$，逐根核對多項式值為零、排序、不同與 $V(-B)-V(B)$ 的完整計數。外側開區間是 $(-\infty,r_1)$、$(r_k,+\infty)$；任一臨界值是單獨的 `section_x` 胞。

## 4. 垂直提升與符號不變性

對每個 `open_x` 胞選取規範有理樣本 $x_0$；每個 `section_x` 以臨界根的確切有理值為 $x_0$。在該處重新評估所有 $a_i(x_0)$、$b_i(x_0)$：非零 $a_i(x_0)$ 所對應的垂直根為 $y_i=-b_i(x_0)/a_i(x_0)$。把相同值併入同一 `section_y`，間隙生成 `open_y`；所有樣本均為有理數。

在每個 `open_x` 胞內，$a_i$ 的正負固定；$R_{ij}$ 若非恆零，其正負亦固定。因此兩個垂直根函數不可在此區間交換順序；若 $R_{ij}\equiv0$，則兩個根函數在它們都定義的地方恆相同。垂直根的連續性和實數中間值定理保證各開胞／曲線截面上的多項式符號不變。`a_i=0` 的來源原子由 $b_i$ 根分割保證同樣不變。

`section_x` 時，即使 $a_i(x_0)=b_i(x_0)=0$ 導致整條垂直線上原子恒為零，也要保留原子符號零；不得直接丟失這條來源資訊。

## 5. 量詞結論與回譯

`EXISTS` 真值：所有覆蓋來源盒的二維胞中，存在一個來源域內、公式成立的胞。由於本子語言所有臨界截面有理，並且所有垂直截面在規範 $x_0$ 上根為有理，每個非空胞都具有直接可重算的有理樣本。

`FORALL` 真值：不存在來源域內、公式不成立的胞。只有完整投影根清單與全部提升胞均被獨立核對後，才能宣告全稱結果。

`decisive_cell=[i,j]` 只在 `EXISTS=true` 或 `FORALL=false` 時提供有理來源見證／反例；在 `EXISTS=false` 或 `FORALL=true` 時為 `null`。

## 6. Receipt 與驗證獨立性

正式 receipt 包含：完整來源、來源 SHA-256、投影因子、平方自由乘積、完整臨界根、有理樣本、每個垂直根的等式來源索引、每胞原子符號、原始域內判斷、布林真值、量詞結論及禁用聲稱。

`producer.py` 使用稠密有理多項式；`independent_checker.py` **不匯入 producer**，使用另一套稀疏次數字典、有理多項式 Euclid／Sturm 及來源重建。任何由 `False` 偽裝成 `0` 的證書欄位均會按型別拒絕。它們共享已知數學定理，不能僅憑「兩套 Python」宣稱 Lean 形式化。

## 7. M15 語義交叉接口

若全部原子都與 $y$ 無關，即 $a_i\equiv0$，且 $y$ 來源域是非空的有理端點區間，則二維 `EXISTS` 與 `FORALL` 的真值精確等於原 M15 在同一 $x$ 區間與公式上的真值。本包保存九份原始 M15 receipt 與 M16 receipt；Windows 模式必須先驗 M15 來源 SHA／祖先，再調用真正原始的 `agpm_m15.independent_checker`，獨立重建翻譯並核對九份真值一致。M15 的原始 PowerShell 插值語法缺陷不在本輪改動，故直接調用其 Python 檢查器與測試。

附加偽證掃描：另以固定 seed 產生 350 組二維來源，313 筆獲得證書並通過反向結論拒絕測試，37 筆保持 UNKNOWN；25,353 個有理測試點只用來搜尋反例，**不承擔全域性證明責任**。

## 8. 必須保留的 UNKNOWN

- 任一非有理的投影臨界根，即使 M15 對相應一變數問題已能解決，在 M16 的二維提升語言內仍必須拒絕宣稱 CAD 已完成。
- 一般 $y^2$／高次 $y$、不支援的代數系數、完整二元多項式 CAD、交錯量詞、超維幾何、複解析零點、未經證成的 Galois／算術定理，均不是本輪可證明域。
- 資源預算超限與不存在合法證書不同。只准回覆 `UNKNOWN` 或拒絕，不得將失敗改判真假。
- 沒有新的 RH、GRH、BSD、Moser 定理，也沒有 Lean／Coq 機械形式化宣告。

## 9. Windows 執行

使用獨立 worktree 從 `cc696fd` 建 `feat/agpm-m16-vertical-affine-cad`。解壓後從包根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M16_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM-M16' -FullHistory
```

原 Windows 工作樹保持唯讀，所有新資料以不同路徑或新分支追加。本輪腳本不合併、不推送、不修改原歷史。`-FullHistory` 將追加 M15、M14、M13、M0～M12 原始測試；M15 有一份舊版 `.ps1` 語法錯誤，故本輪只執行其已驗收的 Python 原始 Checker 和 tests，**不執行已知不可解析的舊 `.ps1`**。
