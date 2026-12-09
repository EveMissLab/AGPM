# AGPM–M22｜高次代數基底、泛型共同因子與統一次結果式證書：可執行契約

版本：2026-11-16；父版：AGPM–M21 `1342e2f8bd64ec1204bda515d2141c411507e712`（已修補的 GitHub 提交）。

## 來源與證書範圍

來源沿用 `agpm-m20-higher-fiber-source-v1`，即二維有理多項式 $P_i(x,y)$，每一個 $y$ 次數至多四、每個 $y$ 係數的 $x$ 次數至多二，原子數量一至三，允許 `=, !=, <, <=, >, >=`、有界深度的 `all/any/not`、單一對 $(x,y)$ 同時作用的 `EXISTS` 或 `FORALL`。定義域允許無界，但端點只能是帶開閉旗標的 canonical 有理數。不接受浮點數、混合量詞、三維以上來源及未形式化的超越約束。

正式收據：`agpm-m22-algebraic-factor-normalized-cad-v1`，包含 `source`、`source_sha256`、`route`、`proof`、`result`、`scope_guards` 與 `method`。

- `M21_NATIVE`：從原版 M21 已認證收據作嚴格包裝；Checker 用 byte-pinned M21 原 Checker 核驗，不修改舊版真值。
- `NORMALIZED_LIFT`：允許不受信任的外部因式分解見證；先驗證每條原始多項式的精確乘積恆等式，再以去重的因子族建構可檢查的次結果式投影鏈，最後做完整實根隔離及二維提升。

## 因子見證與投影

`factor_witness` 對每一來源原子有 `unit` 及 `factors`。每個因子包含密集有理 $\mathbb Q[x][y]$ 係數列及正整數 `power`。只有係數恆等式精確成立才接受；因子可含重複次數，不得省略乘數、增加未證因子或偷偷改變來源方程。乘式中的單位為有理數，不允許把非零的 $x$ 多項式當成恆非零單位。所有不同因子在有理常數歸一化後去重；其重數保留在原始多項式與來源布林語義中。

對去重因子重算導係數、允許的 y 邊界值、判別式／結果式相關次結果式係數。每一正次數因子必須泛型平方自由，任意兩個不同因子必須泛型互素。若 reduced family 的投影恆等式再度變零，不允許假稱已完成；須交更細因子見證或保留 UNKNOWN。

投影係數沿用 M20 原生 determinant subresultant 定義。生成器按行遞迴計算行列式，Checker 按列重新計算，且從 source 而非宣告的投影清單重建全鏈。所有次結果式係數、投影多項式和平方自由基底多項式必須逐項一致。

## 高次代數根與封閉域運算

臨界 $x$ 根一律由有理 Sturm 隔離區間指定，並核對所有臨界實根均已列出：

1. `rational`：給精確有理數及包含它的區間，代入臨界多項式確實為零。候選可用有界的有理根定理枚舉，但整體完整性由 Sturm 根數驗證，而非由枚舉範圍假設。
2. `algebraic`：給二、三或四次首一最小多項式、唯一根區間，以及有限質數不可約性證書。Checker 將係數化為 primitive integer polynomial，在所給質數模域枚舉所有不超過一半次數的首一因子；若存在因子即拒絕。此模質數不可約性是允許入域的充分條件，不是所有有理不可約多項式都必具有本版本支援的見證。

對選定的根 $\alpha$，在 $K=\mathbb Q[\alpha]$ 內作精確加、乘、逆與高次約化。對 $K[y]$ 以 Euclid GCD、平方自由化與 Sturm 鏈完整隔離實根；特殊纖維的重根、全零來源式、根合併、布林與 y 邊界全部重算。所有平方自由多項式的實根數必須等於收據提供的互斥隔離區間數量。幾何像集重疊不得被偷換成來源共同見證。

## 明確資源與安全界線

- 基底最小多項式次數：二、三、四。全部本輪使用的模質數證書為 `2,3,5,7,11,13,17,19,23,29,31,37,41,43,47` 中的一個。
- 以 M20 現有投影上界為底：投影因子至多 70，總次數至多 45，平方自由臨界多項式次數至多 20。
- 新路線不同 $x$ 臨界實根至多 13，整條特殊 $K[y]$ 根多項式次數至多 16，隔離互異實根至多 16，全部二維胞至多 520。
- 因子見證每原子至多五項，每項重數至多四，去重後最多六個因子；必須滿足完整乘式恆等式。
- 有理根定理的候選列舉與代數符號決定皆有固定計算預算；預算不足只能 `UNKNOWN`，不能宣告數學假。
- `SOURCE_REJECTED` 與 `UNKNOWN` 分開：前者是不合法輸入，後者是合法但未找到可驗收證書。任何不合標籤或偽造證書由 Checker 返回 `REJECT`。

## 信任邊界與 Windows 驗收

`src/agpm_m22/producer.py` 完全不可信。`src/agpm_m22/independent_checker.py` 不導入 M22 producer；從原始方程與因子見證重建乘式，並以 byte-identical M20 column determinant checker 重算整條投影鏈。M21 原生收據由未修改的 M21 Checker 重播。M22 producer 與 checker 共用的低層 `field.py`、`factors.py` 必須作為明示的精確算術信任基礎；它們的數學定理未由 Lean／Coq 機械化。

執行 `powershell -ExecutionPolicy Bypass -File .\M22_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM-M22' -FullHistory`。完整模式先確認 `1342e2f8` 位於祖先鏈、M21 已修補檔 SHA-256 及其全部舊來源，再以獨立的 Python 程序重播 M21～M0 歷史證書與單元測試。不執行 Git commit、push、merge，不修改歷史原稿。

狀態：`RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`、`MULTIVARIATE_QE=false`。這是一套受限且條件明確的全域二維證書演算，不是任意多變數 CAD。
