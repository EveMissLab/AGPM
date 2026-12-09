# AGPM–M21｜獨立 Checker 的信任邊界與對抗性測試

M21 驗證器 `agpm_m21.independent_checker` **不引用** M21／M20 的 producer。它通過 byte-pinned M20 原始 independent checker 重新計算來源投影的完整 Sylvester／次結果式係數鏈，並檢查全部基底臨界根之來源。對新二次基底纖維，M21 Checker 再依原來源重建 $K=\mathbb Q(\alpha)$ 的精確纖維多項式、GCD 次數、Sturm 根隔離、全部符號胞與量詞真值。

但 M21 producer 與 Checker 共用 `quad_field.py` 的二次數域基本運算，也共用 M20 的有理數稀疏／密集多項式運算。這是明確的**共同可信核心**，不能將兩套程式說成相互完全獨立的形式化證明。共享數學引理包括二次域不可約性、代數元素符號、Sturm 根數及投影定理；任何一條錯誤都可能影響兩條路徑。

本輪外部 SymPy 交叉測試只對 20 個特定多項式的不同實根數提供第二條非同構檢查，不能替代一般數學證明，也不進入標準函式庫可信核心。若本地無 SymPy，依然可以執行完整 M21 驗收。

反篡改驗證必須拒絕：改動真值、真假 bool 轉成 int、改動 source SHA、改動原 projection factor、漏列 x/y 根、偽造二次最小多項式、變更 y 原子符號、改動開閉端點的合法性、修改 `general_cad` 或 `rh_proved`、透過切換路由逃避 M20 原始 Checker。

`SHA256=PASS` 是發行檔案完整性判準而非數學證明；`STRESS=PASS` 是反例嘗試的結果而非整域搜尋完成。僅當父版來源 pinned、所有 Checker 及精確數學引理的契約均被滿足時，才能在明確的受限語言內回譯全域證書。
