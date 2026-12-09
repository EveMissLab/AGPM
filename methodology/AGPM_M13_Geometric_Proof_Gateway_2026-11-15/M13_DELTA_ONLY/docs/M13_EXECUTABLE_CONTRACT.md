# AGPM–M13 執行契約：投影的合法證書方向

## 來源型別

`agpm-m13-geometry-source-v1`：

- `theory` = `FINITE_RATIONAL` 或 `REAL_AFFINE`；不推斷其他數域。
- `dimension`: 1–8；`projection_chain`：1–6 階、各階 1–8 維有理線性矩陣，無自動浮點型別。
- `constraints`：來源有限合取、每行 `coeffs * x <= bound`，全部為 canonical `Fraction` 字串。
- `target`：至少一行、最多 20 行的目標幾何有理仿射非嚴格不等式。
- `scope`：實數模型只能是 `ALL_REALS`；有限點模型只能是 `DECLARED_FINITE_SET`。
- `points`：實數模型必須 null；有限點模型必須是明示 1–128 個不同有理向量。

## 可接受的已證模式

| 模式 | 檢查規則 | 可宣告 |
|---|---|---|
| `GLOBAL_DISJOINT` | 非負 Farkas 乘數使全部來源與目標拉回行相加為 $0\le b$，且 $b<0$ | 對**所有實數來源點**，不可能同時滿足來源與目標 |
| `GLOBAL_INCLUDED` | 對每一條目標拉回不等式，以非負來源行組合重建係數，且上界不超標 | 對**所有符合來源限制的實數點**，投影必屬目標 |
| `GLOBAL_WITNESS` | 有理明示原始點；重算來源與目標每一行 | 存在一個合法實數來源見證 |
| `FINITE_AUDIT` | 逐一重新評估全部**已聲明的有限來源點**與投影纖維 | 有限模型的 FULL_IMAGE、FULL_SOURCE、空交與非飽和反例 |

證書 `source_sha256` 是 JSON 內容指紋，不代表來源檔已由第三方真實性證明。外部檔案認證必須另有 pinned source。任何超出原來源宣告的全球／通用命題不得使用。

## 反例門檻

設有限來源包含 `(0,0)`、`(0,1)`，投影 $e(x,y)=x$；來源謂詞為 $y=0$，目標為 $e=0$。目標幾何像集 `FULL_IMAGE` **真**，但來源 `FULL_SOURCE` **假**。此反例被列為必要回歸。

## 可信核心

- 生產器 `producer.py` 不可信，可以提出任意乘數或有限模型收據。
- `independent_checker.py` 不匯入 producer，從原始來源重算線性映射、有限真值或 Farkas 恆等式。
- Python 的整數與 Fraction 算術假設為正確執行；Farkas 規則的數學可靠性由論文推導及標準參考承擔，並非本輪已由 Lean/Coq 形式化。
- 本輪沒有一般非線性消元、無界格網遍歷、任意超越函數、複分析零點定位、拓樸同調、微分方程及任意集合公理擴充。
- 不將任一有限圖像、格點數據或計算成本帳本外推為 RH、GRH、BSD 及其他未解猜想的證明。

## 研究隔離

父研究：`feat/agpm-m12-cross-strategy-cost-audit`，提交 `6ff0ba20651b8aaa915a9b988ae0753df702f612`。本增量只應在新的 M13 分支加入，不應覆寫 M0–M12、RH-R20 或仍在本地研究的 Moser W0。
