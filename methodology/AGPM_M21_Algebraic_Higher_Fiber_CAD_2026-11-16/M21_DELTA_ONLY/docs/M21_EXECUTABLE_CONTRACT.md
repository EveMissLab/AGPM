# AGPM–M21｜精確二次代數基底與高次纖維 CAD 證書：可執行契約

版本：2026-11-16，v1.0。父版：AGPM–M20，GitHub `0114f9eb0c19f9a332abdef1fe053c4a4c042740`。

## 許可的來源與路由

保留原始 `agpm-m20-higher-fiber-source-v1`；原子在 $y$ 方向至多四次，各 $x$ 係數至多二次，最多三個原子。允許 `=, !=, <, <=, >, >=`，`all/any/not/atom`，一個同時量化 $(x,y)$ 的 `EXISTS` 或 `FORALL`。來源域可有界或無界，端點必須是 canonical 有理數並附精確開閉旗標。不可輸入浮點近似、混合量詞、四次以上 $y$ 多項式或二次以上 $x$ 係數。

`M20_NATIVE`：若原版 M20 producer 已產生完整證書，M21 只作型別化包裝，並交給 byte-pinned M20 原版獨立 checker 驗收，不重新定義原命題。

`ALGEBRAIC_LIFT`：若 M20 回傳 UNKNOWN 而 M20 原投影及次結果式鏈仍完整，且平方自由投影多項式的所有實根皆有一對有理隔離端點並通過 Sturm 全根數檢查，則允許以下兩種根描述：

1. `rational`：原根有 canonical 有理值，處於隔離區間內，且代入投影多項式精確為零。
2. `quadratic`：給出一個有理首一、不可約、具有兩個不同實根的二次多項式及唯一根隔離區間；該多項式須精確整除原投影多項式。對其選定的代數根 $\alpha$，所有 $y$ 纖維係數在 $\mathbb Q(\alpha)$ 內精確運算。

目前 quadratic 最小多項式必須作為原投影因子清單中的二次因子被發現；不宣稱已實作任意高次最小多項式抽取。任何無法完整表示的基底根、泛型零結果式、泛型重因子或超出算術預算的情況必須維持 `UNKNOWN`，不授與真假結論。

## 必備的數學證書

- 原始 source SHA-256，M20 完整的 `projection_factors`、`critical_squarefree`、`subresultant_ledger`，Checker 使用原 M20 獨立投影程序重算。
- 所有基底臨界根的隔離區間、最小多項式或有理值，Sturm 根數及整除檢查；不可遺漏任何一個實根。
- 二次域 $K=\mathbb Q[\alpha]$ 內的精確算術：由 $\alpha^2+b\alpha+c=0$ 化簡係數，根據隔離區間確定符號，對 $K[y]$ 作 Euclid GCD、平方自由化及 Sturm 實根計數。
- 二次基底截面上所有垂直根的有理隔離區間與完備根數；所有原子符號、開閉邊界、來源布林真值均由 Checker 重新算出。
- 每條普通開基底胞改用被完整投影根分割的有理測試截面，交由原 M20 獨立 Checker 核查。
- `EXISTS`：任一合法真胞支持存在；`FORALL`：無合法反例胞支持全稱。`truth` 必須是嚴格 Python `bool`。

## 可信與資源邊界

M21 checker 不匯入 M21 或 M20 producer。它會呼叫 byte-pinned M20 **independent checker** 重算原投影與 M20_NATIVE 證書；新二次域基本運算、Sturm 鏈與 K[y] Euclid 演算屬 M21 共同低層數學可信基礎，尚非 Lean／Coq 形式化成果。

來源上限：投影多項式次數最多 20，基底互異臨界根最多 12，代數纖維根最多 14，二維胞最多 390。基底有理根搜尋使用 $|x|\le16$、分母 $\le24$ 的有界搜尋，其完整性**不被假設**：若未找到候選，任何證書都不得據此宣告無根；須留 UNKNOWN。

M20 原始來源、資料與自我檢查器有 34 筆 SHA-256 釘選，含 21 份固定來源、6 份 Python 原始碼及 7 筆來源契約／證據／測試／腳本。任何上游缺失、祖先鏈錯誤或 byte mismatch 必須停止完整本地驗收。

狀態：`RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`、`GENERAL_QE=false`、`ALL_ALGEBRAIC_BASE_DEGREES=false`。
