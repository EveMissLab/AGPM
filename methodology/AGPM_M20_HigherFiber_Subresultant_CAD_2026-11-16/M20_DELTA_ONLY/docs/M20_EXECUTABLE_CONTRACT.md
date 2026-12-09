# AGPM–M20｜高次纖維與一般化次結果式鏈：可執行契約

版本：2026-11-16 / M20 v1.0。父版：M19 已修補 GitHub 提交 `e38901a5b547b27e3724bf1da5de27d0a27f4ad1`。

## 1. 實際適用域

- 兩個實數變數 $x,y$；所有來源係數為 canonical `Fraction` 字串，數值計算不接受浮點。
- 每份來源最多三個原子，原子 $P_i(x,y)$ 對 $y$ 的次數不超過四，對 $x$ 的各係數次數不超過二。
- `formula` 可使用 `all`、`any`、`not` 與 `atom`，單一共同量詞為 `EXISTS` 或 `FORALL`，即同時遍歷來源域的 $(x,y)$。**不實作交替量詞。**
- 來源域 $x,y$ 均可無界，亦可使用有理端點及精確開閉旗標；浮點、非法端點、非法原子及型別偽造須拒絕。
- 對 $y$ 的高次來源採**保守 well-oriented 子域**：泛型自判別式型結果式、任兩來源多項式的泛型結果式不可恆等於零；全部基底臨界實根必須在事先宣告的有理搜尋網格中找到，並用 Sturm 全實根數驗證沒有漏根。
- 全部投影因子最多 70、其總次數不超過 45、投影平方自由多項式次數最多 20；臨界基底實根最多 12、單一垂直纖維互異實根最多 14、累計幾何胞最多 390。

**例外**：M19 的二次纖維退化與無理代數 $x$ 截面仍屬已封存能力；本版 M20 **不覆蓋或取代** M19。在 M20 新高次路線中，泛型重因子／共同因子、無理臨界基底根、資源超限等標記 `UNKNOWN`，不得發出假的全域真假證書。

## 2. 來源格式

`agpm-m20-higher-fiber-source-v1`：

```json
{
  "schema": "agpm-m20-higher-fiber-source-v1",
  "source_id": "CUBIC_Y3_MINUS_X",
  "variables": ["x", "y"],
  "atoms": [{"coeffs": [["0", "-1"], ["0"], ["0"], ["1"]], "relation": "="}],
  "formula": {"atom": 0},
  "quantifier": "EXISTS",
  "domain": {
    "x": {"lower": null, "upper": null, "lower_closed": false, "upper_closed": false},
    "y": {"lower": null, "upper": null, "lower_closed": false, "upper_closed": false}
  }
}
```

`coeffs[k][j]` 是 $y^k x^j$ 的有理係數，所有係數順序為**升冪**。零係數不能以缺欄冒充其他位置。輸入二維多項式可降至常數或在特殊 $x$ 纖維上整式零化。

`REJECTED_SOURCE` 代表來源格式不合法；`UNKNOWN` 代表合法來源但 M20 無法閉合其證書。兩者皆不產生全域證明。

## 3. 次結果式鏈與投影

每一組對 $y$ 真正有正次數的 $(P,Q)$ 建立含 $k=0,\dots,\min(m,n)-1$ 的行列式次結果式係數鏈。對 $\deg_y P\ge 2$，包含 $(P,\partial_yP)$；對每兩個正次數原子，包含 $(P_i,P_j)$。

- $k=0$ 係數是 Sylvester 結果式；非零性是新路線的硬前提。
- 各 $k$ 次次結果式的**全部非零**係數多項式，其在 $x$ 的零點皆加入臨界投影集合；來源的全部非恆定係數、所有有理 $x$ 定義域端點，以及有理 $y$ 端點的代入多項式同樣加入。
- 各投影因子做有理首一化、乘積平方自由化、精確 Sturm 總根數與**全部實根有理精確認證**。有無理實根或搜尋網格外有理根即 `UNKNOWN`。
- 每個有理臨界 $x$ 重新專化原多項式；完整計算 $y$ 互異根與對應符號胞。原多項式在整條特殊纖維上化為零時，其符號為零，不能假造根。
- 開基底區間採有理見證點；其上符號不變性依賴所有非零首項、結果式、專化邊界與連續根分支的合法性，**不能只靠該見證點抽樣**。

## 4. 固定 receipt schema

`agpm-m20-higher-fiber-subresultant-cad-receipt-v1`：

- `source` 與 `source_sha256`：原始 JSON 及其 canonical SHA-256。
- `proof.projection_factors`、`critical_squarefree`、`subresultant_ledger`、`critical_x_roots`、`x_cells`。
- 每個 `x_cells` 有 `fiber_root_squarefree`、唯一有理隔離區間清單、`fiber_rank_profile`、交替的 `open_y`／`algebraic_y_root` 幾何胞。
- 每個幾何胞有全部原子精確符號、來源域成員判定與原始布林公式真值；整體結果含 `quantifier`、真正 bool `truth` 與 `decisive_cell`。
- 所有證書使用 `scope_guards` 明確禁止 RH／GRH／BSD／Lean／通用 CAD 等越界宣告。

## 5. 獨立 Checker 的嚴格責任

- 不能引用 M20 的 producer 或 projection 模組。
- 應用另一條**按列展開**的次結果式行列式重算演算法，逐項比對完整係數鏈；生產器採按行的位元遮罩遞迴行列式。
- 在實際有理基底截面上，用 Euclidean GCD **重算**成對多項式與自身導數的 GCD 次數，對照 producer 提供的 Sylvester 矩陣秩差記錄。
- 全部基底臨界實根須以 Sturm 精確根數核對；全部垂直代數實根須有相互分離的有理隔離區間，並通過根數補完檢查。
- 對每個代數根截面，用精確 GCD／隔離細化判斷原子、端點的正零負，重新建立全部來源域旗標及布林結果；不能使用浮點比較。
- 只要來源指紋、任一子結果式、代數根區間、胞數、符號、來源端點、真值、證明地位有不符，必須拒絕。

## 6. 工程地位與上游隔離

- 數學引理為標準 Sylvester／次結果式、Sturm 與受限 sign-invariant CAD 的條件式應用；**尚未完成 Lean／Coq 驗證**。
- Python Checker 不等同已形式化可信核心；SymPy 比對與有限樣本只可作附加錯誤偵測。
- M20 僅在 M19 `e38901a5` 的獨立工作樹上新增 `M20_DELTA_ONLY`；不覆寫 M19 修補後 `build_reference.py`、歷史憑證與 105 項 SHA-256 清單。
- M19 歷史來源由 `references/M19_ORIGINAL_SOURCE_PIN.json` 指定 12 筆 bytes/sha。`-FullHistory` 必須重跑 M19～M0 原驗收，不得以預驗收結果代替。
- 絕不自動 Git commit、push、merge，也不修改 `main`、Moser、RH、BSD。

聲稱標記：`M20_RESTRICTED_HIGHER_FIBER_CAD = FINITE_EXECUTABLE_REFERENCE`；`GENERAL_CAD=false`；`MULTIVARIATE_QE=false`；`LEAN=false`；`RH=false`；`GRH=false`；`BSD=false`。
