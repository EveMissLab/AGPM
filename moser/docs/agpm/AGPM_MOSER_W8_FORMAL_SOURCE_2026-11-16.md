# AGPM × Moser W8｜八法向有理傾斜、精確面積下降與幾何事件核查

**英文題名**：AGPM–Moser W8: Rational Facet-Normal Tilt Certificates, Exact Area Descent, and Active-Facet Guards  
**日期**：2026-11-16  
**研究類型**：受限幾何最佳化的可重播證書；不主張 Moser 全域最優、競爭性面積界限或通用形式化證明  
**正典來源**：本 UTF-8 Markdown；公式僅採 `$...$` 與 `$$...$$`  
**上游**：已核查的 W7 完整八面下降收據、W6 的 W5 連續角度證書、W3 網格字典與 AGPM-M1

## 摘要

W7 允許八條固定法向的支撐距離各自內移，於有界格點搜尋得到精確面積 $527387769/134217728$，但其停止條件只涉及固定法向下的下一個單面支撐距離步長。W8 在此結果上新增有理法向傾斜：法向向量與相鄰支撐線交點一同改變，所有八面仍須保持有效且嚴格凸，容器 bounding-box 中心的位移必須重新計入每個曲線放置。搜尋的候選再以 W6 精確餘量與保守坐標外包絡證明原始連續角度放置仍有效，並以 W5 獨立 Checker 重新核查全字典。

W8 有界、固定支撐方程右端的格點搜尋完成 12 次方向調整，僅在第 1 條（零起算）的有理切向傾斜格數非零。所得新面積

$$
A_8=\frac{141569446204936791}{36028792187125760}
$$

小於 W7 的精確面積，且新容器之 1,089 條網格路徑均獲 W5 的連續角度 SE(2) 證書接受。下降量很小，不代表當代 Moser 問題的前沿面積結果。

## 1. 研究命題、證據型別與限制

給定 W3 的標準化弧長一 Lipschitz 曲線類 $\mathcal C_1$，以及 $n=2,q=1/4$ 的有理外包絡字典 $\mathcal D$。字典包含 1,089 條有理網格路徑，不能把每條網格路徑誤稱為恰有單位弧長的曲線。W3 的插值與量化引理給出任一合法曲線到某條字典折線的一致歐氏誤差界：

$$
\sup_{t\in[0,1]}\|\gamma(t)-P(t)\|_2\le\varepsilon,
\qquad \varepsilon=\frac{1}{2n}+q=\frac12.
$$

以 $E(2)$ 表示含反射的歐氏剛體群，$SE(2)$ 表示只含平移與旋轉的保向子群。本輪全部成功放置沿用保向 W6 角度胞，因此所得證書保持 $SE(2)$ 的語義；不必允許反射。

W8 的證書聲稱為：指定且被完整核查的粗網格字典路徑，各自存在一組固定平移和一個**整個實數 Cayley 半角區間均可行**的保向旋轉胞。以 W3 解析引理作為明示外部數學責任，這構成標準化曲線類的非競爭性覆蓋證據；不給出最小面積的任何下界。

## 2. 受限的八個有理法向變數

沿用 W7 已認證的八條法向 $n_i=(a_i,b_i)$，順序為

$$
\begin{gathered}
n_0=(0,-1),\ n_1=(1,-1),\ n_2=(1,0),\ n_3=(1,1),\\
n_4=(0,1),\ n_5=(-1,1),\ n_6=(-1,0),\ n_7=(-1,-1).
\end{gathered}
$$

在 W7 的支撐常數 $h_i$ 不變的條件下，令每條法向傾斜為

$$
\widetilde n_i(k_i)=n_i+\frac{k_i}{32768}(-b_i,a_i),
\qquad k_i\in\mathbb Z,\quad |k_i|\le48.
$$

這使法向方向變化了 $\arctan(k_i/32768)$，同時法向的模長也改變。**這不是單位法向在固定有向距離下的純旋轉**；本輪固定的是有理支撐方程的右端 $h_i$，並允許其幾何距離隨法向模長變動。此區分可防止將有理向量更新誤寫成等距繞點旋轉。

八邊形定義為半平面交：

$$
K(k)=\bigcap_{i=0}^{7}\{x\in\mathbb R^2:
\widetilde n_i(k_i)\cdot x\le h_i\}.
$$

由相鄰支撐線的精確有理二維線性系統求出頂點 $v_i$：

$$
\begin{pmatrix}
\widetilde n_{i-1,x}&\widetilde n_{i-1,y}\\
\widetilde n_{i,x}&\widetilde n_{i,y}
\end{pmatrix}v_i=
\begin{pmatrix}h_{i-1}\\h_i\end{pmatrix}.
$$

若任一相鄰行列式為零、面無效、逆時針順序錯誤、非嚴格凸或任一頂點不滿足全部八個半平面，該候選立即拒絕。這是明示的幾何事件防線，不是假設面拓撲永遠不變。

新多邊形面積使用精確鞋帶公式：

$$
A(k)=\frac12\sum_{i=0}^{7}
(v_{i,x}v_{i+1,y}-v_{i,y}v_{i+1,x}).
$$

所有係數與比較採 Python `Fraction`；不引入浮點預判作為數學證書。

## 3. 方向變動引入的支撐餘量成本

令 W6 基準容器支撐常數為 $B_i$，已由 W7 checker 獨立重算的 W6 選中 Cayley 放置餘量為 $\delta_i\ge0$。對原始 W6 選中路徑頂點 $p$、選中角度胞的任意實數半角參數 $u$，記其放置座標為 $z_{p,u}$。W6 所保證的全胞保守不等式是

$$
n_i\cdot z_{p,u}
\le B_i-\varepsilon\|n_i\|_1-\delta_i.
$$

由 W6 的已核查凸容器可再取得保守坐標界

$$
|z_{p,u,x}|\le M_x=\frac{18389}{16384},
\qquad
|z_{p,u,y}|\le M_y=\frac{14413}{16384}.
$$

令法向變化 $d_i=\widetilde n_i-n_i$。則對全部 W6 已選取路徑與任意實數 $u$，有

$$
d_i\cdot z_{p,u}
\le |d_{i,x}|M_x+|d_{i,y}|M_y.
$$

W5 的 canonical 平移會把路徑的包圍盒中心對齊容器包圍盒中心。W6 的基準中心為零，故新容器的中心移動必須使用

$$
C(k)=\left(\frac{x_{\min}(k)+x_{\max}(k)}2,
\frac{y_{\min}(k)+y_{\max}(k)}2\right).
$$

這個 $C(k)$ 是**新頂點重新求得的中心**，不是直接把 W7 的舊中心拿來使用。對應放置為原始 W6 的保向 Cayley 旋轉、原平移，再加上 $C(k)$。

## 4. W8 方向擾動的精確保留引理

**引理 4.1（保守全角度支撐面繼承）**。假定 W7 所引用的 W6 證書已由獨立 checker 接受，且第 2 節的八面交點與凸性條件全部成立。若對每一支撐面都檢查通過

$$
\begin{aligned}
&B_i-\delta_i-\varepsilon\|n_i\|_1
+|d_{i,x}|M_x+|d_{i,y}|M_y\\
&\qquad+\widetilde n_i\cdot C(k)
+\varepsilon\|\widetilde n_i\|_1
\le h_i,
\end{aligned}
$$

則 W6 每一條已選取路徑及其**整個**已選取實數 Cayley 半角區間，經新的固定中心平移後，仍包含在 $K(k)$ 對 $L_\infty$ 半徑 $\varepsilon$ 的向內收縮集合中。

**證明。** 任取一條 W6 已證路徑、其任意頂點、已選角度胞內任意參數。原始支撐面證書與 $d_i$ 的坐標外包絡給出

$$
\begin{aligned}
\widetilde n_i\cdot(z_{p,u}+C(k))
&=n_i\cdot z_{p,u}+d_i\cdot z_{p,u}
+\widetilde n_i\cdot C(k)\\
&\le B_i-\delta_i-\varepsilon\|n_i\|_1
+|d_{i,x}|M_x+|d_{i,y}|M_y
+\widetilde n_i\cdot C(k).
\end{aligned}
$$

加上 $\varepsilon\|\widetilde n_i\|_1$ 並套用本引理條件，即得不大於 $h_i$。線性半平面與凸性保證折線段內所有位置亦成立。由 W3 的歐氏一致逼近界及旋轉、平移保持歐氏距離的事實，合法原始曲線在該放置下可納入新容器。證畢。

注意：這裡保留的是 **W6 已選中的角度與平移規則**。本引理只提供充分條件，並非對所有其他放置不可能性的判準。符號等式與小數測量都不能替代全稱不等式。

## 5. 有界有理座標下降與終止語義

固定每個法向格距 $1/32768$，每輪僅允許一個 $k_i$ 增加或減少 1，且 $|k_i|\le48$。只保留同時滿足以下條件的候選：八面精確幾何有效、引理 4.1 逐面有效、面積比目前候選嚴格更小。從候選中選面積最小者，面積相同時以面索引及正負方向排序做決定性比較。

**狀態 `NO_CERTIFIED_IMPROVING_SIGNED_GRID_NEIGHBOR`** 僅表示固定 $1/32768$ 格距、固定支撐方程右端與固定 W6 放置，已無可接受的下一個單面正負步。它不是對任意方向實數擾動、共同多面變動、放置調整或所有凸集合的局部最優定理。預算用盡而仍有可接受的下一步時，狀態應為 `BUDGET_EXHAUSTED`。

## 6. 主案例與短預算案例

W7 父收據之正典完整重播摘要 SHA-256 為

`c4a78d19abb1035534eec6d2e50769738ff7c208055dd496f3449e16a78412b3`

其中完整下降案例的單筆 W7 證書 SHA-256 為

`4ec9921a46786c9b6d0f31c083334a79db5a879ce836fefc59638b5a14fafbb8`

W8 完整案例用上限 64 步搜尋，實際得到 12 步與下列零起算面法向格數：

$$
(k_0,k_1,k_2,k_3,k_4,k_5,k_6,k_7)=(0,12,0,0,0,0,0,0).
$$

W7 與 W8 面積及差額為

$$
\begin{aligned}
A_7&=\frac{527387769}{134217728},\\
A_8&=\frac{141569446204936791}{36028792187125760},\\
A_7-A_8&=\frac{111069441189}{36028792187125760}>0.
\end{aligned}
$$

其相對下降比率精確為

$$
\frac{A_7-A_8}{A_7}=\frac{12341049021}{15729950808264220},
$$

約 $0.0000784557\%$。這是一個正而極小的數值：W8 展示法向方向自由度確實可創造額外改善，但不應以百分比包裝成幾何常數的顯著突破。

短預算案例只許 4 步，必須回報 `CERTIFIED_RATIONAL_NORMAL_TILT_BUDGETED_DESCENT`，而非假稱格點已停止。

## 7. 獨立證書結構與拒絕條件

W8 producer 發出完整的來源、父證書、法向、精確支撐右端、坐標外包絡、各步軌跡、最終多邊形、八面剩餘餘量及 W5 新容器證書。

W8 checker **不引用 W8 producer 或 W8 core**，而是：

1. 精確驗證來源欄位與父 W7 完整案例證書 SHA-256，並執行 W7 獨立 Checker。
2. 由 W7 已重驗的 W6 父容器與支撐餘量獨立重建法向、支撐線交點與包圍盒。
3. 逐步檢查所有正負方向候選、格數限制、確切面積下降及最小面積優先的 deterministic tie-break。
4. 逐面重算引理 4.1 的保守剩餘餘量，不信任 producer 的數值欄位。
5. 對最終新多邊形重新呼叫 W5 獨立檢查器，核對全部 1,089 條網格路徑、Cayley 連續旋轉條件與 AGPM-M1 來源點見證。
6. 拒絕被竄改的父證書、法向、面積、餘量、最終多邊形、搜尋狀態、W5 證書，以及任何提升至全域最優、競爭性界限、連續方向局部最優或 Lean 機械證明的聲稱。

子證書 SHA-256 僅作可重播內容指紋；它本身不等於數學真值。W7 Checker、W5 Checker、AGPM-M1 仍屬 Python 可審計程式，其底層解析引理尚未在 Lean kernel 中完整機械化，不能誇大驗證等級。

## 8. 驗收與研究隔離

- 來源格式：UTF-8、無 BOM、無控制字元或公式 delimiter 轉寫，數學只用 `$...$`／`$$...$$`。
- W8 只新增三個模組、測試、驗收腳本、原稿與範例；不覆寫 W0–W7、AGPM M0–M12、M13–M16 封包或 RH 分支。
- 以 W7 已驗收完整收據作基準。W8 的完整收據由本地生成並與獨立 Checker 重新核對；Windows Python 3.14.5 是否成功只由執行後的實際終端輸出決定。
- 全域標籤明確維持：`global_moser_optimum_proved = false`、`new_competitive_moser_bound_proved = false`、`continuous_direction_local_optimum_proved = false`、`lean_machine_checked = false`。

## 9. 可重播指令

安裝 W8 增量於已含 W7 參考收據的本地 AGPM 工作樹，在該工作樹執行：

```powershell
$env:PYTHONPATH='src'
python -B scripts/validate_moser_w8_source.py
python -B -m unittest discover -s tests -p 'test_moser_agpm_w8_*.py' -v
python -B scripts/run_agpm_moser_w8.py
python -B scripts/verify_agpm_moser_w8.py
```

或執行 `scripts/run_moser_w8_windows_validation.ps1 -RepoRoot <repo>` 進行 W0–W8 完整回歸與收據核對。

## 10. 結論

**W7 的固定法向支撐距離格點停止，不是一般幾何變動的停止。** W8 以只含有理數的精確法向方向調整，構造了面積更小、保持八面有效並通過 W5／AGPM-M1 全字典核查的新八邊形。它是一個可供後續比較的受限工程與數學證書成果，而不是 Moser 問題的最優性證明。
