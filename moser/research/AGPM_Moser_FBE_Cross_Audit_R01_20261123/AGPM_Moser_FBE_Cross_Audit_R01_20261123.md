# AGPM × Moser｜FBE-R00 的獨立對抗反例與全剛體運動精確排除證書

**English title:** An Independent Four-Segment Adversarial Worm and Exact All-Isometry Farkas Certificate Against the Pinned FBE-R00 Candidate

- **代號：** `AGPM-MOSER-FBE-CROSS-AUDIT-R01`
- **日期：** 2026-11-23
- **作者／研究分工：** GPT-6 獨立研究與程式驗算；供 Neo.K、Gemini 和其他驗證器交叉審查
- **來源 GitHub：** `https://github.com/kakon77777-commits/AGPM`
- **鎖定來源 commit：** `52e685637cc859ca5f9f4efd7ba26aca8807b7d4`（非 `main`）
- **來源文件：** `evidence/AGPM_MOSER_FBE_R00_REFERENCE_REPLAY.json`（GitHub blob SHA `93ad5713a85fcb449922221f22ef016efabb9b87`）、`src/eml_t2a/agpm/moser_fbe_r00_engine.py`、`docs/agpm/AGPM_MOSER_FBE_R00_FORMAL_SOURCE_2026-11-23.md`
- **正式原稿：** 本檔案 UTF-8 LF，不經聊天渲染轉錄；所有正式公式僅使用 `$...$`、`$$...$$`。
- **主結論證據等級：** `EXACT_ALL_O2_PLACEMENT_UNSAT_FOR_PINNED_FBE_SNAPSHOT`、`EXACT_UNIT_ARCLENGTH`、`EXACT_DYADIC_FULL_COVERAGE`、`ROBUST_EPSILON_1_OVER_3000`。
- **不聲稱：** `NOT_MOSER_GLOBAL_OPTIMUM`、`NOT_FBE_METHOD_REFUTED`、`NOT_LEAN_KERNEL`、`NOT_NEW_AREA_LOWER_BOUND`。

---

## 摘要

FBE-R00 藉由 23 條活躍單位蟲形的數值配置得到面積約 $0.252399$ 的非對稱自由邊界凸包，並存有面積精確為 $50485813/200000000$ 的 11 頂點有理化快照。原始研究已誠實標註：此凸包尚非無限曲線族的普適容器。

本文**不重用** FBE 的最佳化器或其 `moser_fbe_r00_checker.py`，從上述 GitHub 鎖定快照中抽取 11 個有理極點，獨立生成一條具有**四段正長直線、總弧長精確等於 1** 的折線 $\gamma_\star$。我們以三條支撐半平面的正 Farkas 乘數組合，將任意旋轉與鏡射的所有姿態經四張有理 Cayley 圖表覆蓋，再以 27 片互不重疊的 dyadic 區間葉證明每個配置都有嚴格矛盾。

**定理：** 這條四段折線對鎖定快照 $K_{\mathrm{snap}}$ **在所有 $O(2)\ltimes\mathbb{R}^2$ 剛體運動下不可放置**。更強的是，若 $K'$ 包含於 $K_{\mathrm{snap}}$ 的半徑 $1/3000$ 歐氏外厚化，該折線仍不可放置。因此，它提供對原 FBE 候選幾何的*正厚度排除證書*，而不是單純數值掃描造成的假逃逸。

本研究亦提供獨立 SciPy 方向掃描、純標準函式庫精確檢查、反篡改測試以及 Gemini 反向稽核規格。此結論**只排除這一個候選凸包**；不否定自由邊界平衡假說作為搜尋策略，更不推出一般 Moser 問題的最優值或最優形狀。

## 一、來源與問題量詞

從 GitHub FBE-R00 的 `exact_rationalized_snapshot` 取 11 個按逆時針排序的有理極點 $p_0,\dots,p_{10}$，設

$$
K_{\mathrm{snap}}=\operatorname{conv}\{p_0,\dots,p_{10}\}.
$$

封存資料的面積為

$$
A(K_{\mathrm{snap}})=\frac{50485813}{200000000}=0.252429065.
$$

此值由本輪獨立 Shoelace 有理程式重算，且每條邊均通過嚴格凸性與全域半平面包含檢查。可機器讀取的 11 點原文位於 `data/fbe_r00_hull_52e6856.json`。

我們要檢查的命題不是「有限 23 條來源曲線能否放入」，而是這一個指定候選 $K_{\mathrm{snap}}$ 能否容納**每一條**單位長可求長曲線。要反駁普適性，只需找到一條單位長曲線 $\gamma_\star$，使

$$
\forall R\in O(2),\ \forall a\in\mathbb{R}^2:\qquad
R\gamma_\star+a\not\subset K_{\mathrm{snap}}.
$$

本研究不假定任何額外「圓形最優公理」，也不把有限取樣當成全實數證明。

## 二、精確四段單位蟲形

選取四條正有理段長

$$
(\ell_1,\ell_2,\ell_3,\ell_4)
=\left(\frac{9}{20},\frac{1}{6},\frac{1}{24},\frac{41}{120}\right),
\qquad \sum_{i=1}^{4}\ell_i=1.
$$

相鄰段的轉角用三個有理 Cayley 半角參數

$$
(t_1,t_2,t_3)=\left(1,\frac14,\frac18\right)
$$

生成，並以

$$
R(t)=\frac{1}{1+t^2}
\begin{pmatrix}
1-t^2 & -2t\\
2t & 1-t^2
\end{pmatrix}
$$

定義精確正交旋轉。從第一段方向 $(1,0)$ 出發逐段旋轉，所得五個頂點如下：

| 點 | $x$ | $y$ |
|---|---:|---:|
| $v_0$ | $0$ | $0$ |
| $v_1$ | $9/20$ | $0$ |
| $v_2$ | $9/20$ | $1/6$ |
| $v_3$ | $439/1020$ | $83/408$ |
| $v_4$ | $13283/66300$ | $7559/16575$ |

每段方向都精確滿足 $u_x^2+u_y^2=1$；每條邊長等於相應的正有理 $\ell_i$，因此折線長度**精確等於 1**。所有頂點與方向都是有理數，沒有開根號近似。

## 三、三支撐邊的 Farkas 消元

對逆時針凸包邊 $e_i=p_{i+1}-p_i$，取外法向量

$$
n_i=(e_{i,y},-e_{i,x}),\qquad b_i=n_i\cdot p_i.
$$

因此 $K_{\mathrm{snap}}$ 具有精確有理半平面表示

$$
K_{\mathrm{snap}}=\bigcap_{i=0}^{10}\{x:n_i\cdot x\le b_i\}.
$$

選取三個面索引 $i,j,k$，構造嚴格正的係數 $\lambda_i,\lambda_j,\lambda_k$，使

$$
\lambda_i n_i+\lambda_j n_j+\lambda_k n_k=0.
$$

其選取由三個法向量的二維行列式給出，故完全可用有理算術確認。在每個旋轉參數區間內，再選出折線上的三個頂點 $v_{r_i},v_{r_j},v_{r_k}$。

倘若旋轉後的**整條折線**可平移至 $K_{\mathrm{snap}}$，這三個被選的頂點必須分別滿足

$$
n_i\cdot(Rv_{r_i}+a)\le b_i,\qquad
n_j\cdot(Rv_{r_j}+a)\le b_j,\qquad
n_k\cdot(Rv_{r_k}+a)\le b_k.
$$

乘上正係數加總、消去平移 $a$ 後，必然得到

$$
\sum_{s\in\{i,j,k\}}\lambda_s\bigl(n_s\cdot Rv_{r_s}-b_s\bigr)\le0.
$$

故只要證明這個左側**對整個姿態區間嚴格大於零**，就立即得到與任何平移無關的矛盾。這也是本研究的全域排他性所需的「新增全域配置約束量」。

## 四、四張旋轉與鏡射圖表完全覆蓋

令 $D_\mu=\mathrm{diag}(1,\mu)$，其中 $\mu\in\{-1,1\}$ 決定是否鏡射。每張圖表使用

$$
R_{\sigma,t}=\sigma R(t),\qquad
\sigma\in\{-1,1\},\quad -1\le t\le1.
$$

對 $\sigma=1$，$2\arctan t$ 遍歷 $[-\pi/2,\pi/2]$；對 $\sigma=-1$，角度額外轉過 $\pi$，遍歷另一個半圓。加入 $D_{-1}$ 後，**所有保向與反向的歐氏剛體運動**都被覆蓋。

固定 $\mu,\sigma$ 和一條 Farkas 三面見證後，消元後的左側恆等於

$$
\frac{P_{\mu,\sigma}(t)}{1+t^2},
$$

其中 $P_{\mu,\sigma}(t)$ 是次數最多二的**有理係數多項式**。在每個 dyadic 區間 $[a,b]$ 上，本輪產生器以全部二次 Bernstein 係數嚴格為正作為充分證書；**獨立檢查器**則不匯入產生器，改為直接計算二次函數在閉區間上的真實最小值（兩端點，以及落在內部時的唯一極小點），要求最小值嚴格大於零。

### 覆蓋結果

| 鏡射 | 半圈圖表 | 嚴格排除葉 |
|---:|---:|---:|
| $\mu=1$ | $\sigma=1$ | 5 |
| $\mu=1$ | $\sigma=-1$ | 9 |
| $\mu=-1$ | $\sigma=1$ | 8 |
| $\mu=-1$ | $\sigma=-1$ | 5 |
| **合計** | **4 張完整圖表** | **27** |

最大二分深度為 5。所有區間以 binary path 表示，獨立檢查器從根節點驗證葉節點恰組成**無重疊、無缺口的完整二元切分**；任何遺失、重複、偽造圖表或非正多項式，均會被拒絕。

由此得到主定理：

**定理 CA-R01.1（特定 FBE 快照全等距放置不可行）。** 對第二節所定義的精確四段折線 $\gamma_\star$ 與第一節的 $K_{\mathrm{snap}}$，有

$$
\forall R\in O(2),\ \forall a\in\mathbb R^2:\qquad
R\gamma_\star+a\not\subset K_{\mathrm{snap}}.
$$

**證明。** 四張圖表覆蓋全部 $O(2)$。每張圖表的所有參數點都位於恰一個或兩個相鄰證書葉；對每葉存在嚴格正 Farkas 三面反證，平移項恆消去。故任一姿態皆不可能。證畢。

## 五、正厚度穩健排除與原數值凸包的連接

此處甚至可以證明對小幅形狀擴張仍不可行。若 $K'\subset K_{\mathrm{snap}}+\varepsilon\overline B(0,1)$，則每一面必滿足

$$
n_i\cdot x\le b_i+\varepsilon\|n_i\|_2
\le b_i+\varepsilon(|n_{i,x}|+|n_{i,y}|).
$$

對第四節每個證書葉，設其 Farkas 多項式在 $[a,b]$ 上的精確最小值為 $m>0$。因 $1+t^2\le2$，只需

$$
\varepsilon<\frac{m}{2\sum_s\lambda_s(|n_{s,x}|+|n_{s,y}|)}
$$

即可維持反證。獨立檢查器逐葉求最小，得到全域有效保守閾值約 $0.0004573443244$，嚴格大於 $1/3000$。

**定理 CA-R01.2（顯式厚化穩健性）。** 若

$$
K'\subseteq K_{\mathrm{snap}}+\frac1{3000}\overline B(0,1),
$$

則對全部 $R\in O(2)$ 與平移 $a$，$R\gamma_\star+a$ 仍無法包含在 $K'$ 中。

**與 Gemini 原數值凸包的關係。** GitHub `moser_fbe_r00_engine.py` 的 `_exact_rational_snapshot` 使用 `Fraction(round(float(x)*10000),10000)`，對原本每個放置頂點逐座標捨入。假如封存的 snap 收據確實由原 `placed` 陣列產生，則每個原始浮點頂點與其 snap 點的歐氏距離至多 $\sqrt2/20000<1/10000$。凸包運算保留這個偏差上界，故原數值凸包必包含在 snap 凸包的 $1/10000$ 外厚化之內。由定理 CA-R01.2，原始數值候選亦不可容納 $\gamma_\star$。

請注意：**這個來源對接推論以 GitHub 生產器與回放資料確實一致為前提。** 本研究沒有重新執行整個 23 蟲演化最佳化器，因此不把該來源連結偽稱為第三方完全重播。

## 六、數值交叉驗算與離散角度陷阱

另以獨立 `scipy.optimize.linprog` 實作，在每個固定旋轉角度下對平移與違規鬆弛量求線性規劃最小值，然後局部精細化角度。得到以下**僅供診斷**之數字：

| 曲線手性 | 採樣角度數 | 最小違規量（近似） | 判定 |
|---|---:|---:|---|
| 原形 | 1,440 | 0.003607006 | 數值正餘量 |
| 鏡像 | 1,440 | 0.003738784 | 數值正餘量 |

這些數值不是主證明。主證明是第 3–5 節的 27 個全有理數區間反證。

為辨認錯誤模式，原先以**240 個旋轉角度**搜尋五段折線時曾得到假陽性：粗格違規約為 $+0.00514$，但切換 4,096 個角度後變成約 $-0.000295$，意味該候選其實可能放入。這段失敗探索保存於 `data/numeric_search_5seg_seed57.json` 及 `data/probe5.log`，防止未來誤用粗網格搜尋結果作為全域不可行證明。

## 七、對 FBE-R00 與未來 FBE-R01 的影響

本輪只推出：**鎖定的 FBE-R00 11 點有理化凸包不是普適容器，且至少有一個明確可重建的四段蟲形在完整全等距配置自由度下不可放入。**

這不是對 FBE 平衡策略的否定。反而提供新的、可由機器獨立驗收的強迫曲線，應加入後續對抗池與修剪方向。

下一輪建議：把 `CrossAudit4_9_20` 加入 FBE 引擎，並且在演化最適化後要求下面四種分層收據：

1. **數值候選層**：新 FBE 邊界與共同凸包面積、以及是否包含本蟲。
2. **精確配置層**：對加入本蟲的新凸包，重新驗證所有活躍曲線的真實單位弧長與精確有理放置。
3. **全方向證書層**：對新候選展開旋轉覆蓋，不允許只使用 36／48 角的數值搜尋失敗結論。
4. **全曲線普適與唯一性層**：有限池通過仍不可升格為無限曲線族普適；全域最優面積與等號剛性仍保留 OPEN。

本輪**沒有修改** GitHub、沒有提交到任何分支，也沒有宣稱取得一般 Moser 蟲問題的新面積上界或下界。

## 八、程式、證書與可重播性

核心檔案：

- `data/fbe_r00_hull_52e6856.json`：GitHub 鎖定 11 頂點的最小原始摘錄。
- `data/candidate_adversarial_unit_worm.json`：四段精確有理蟲形及 Cayley 轉角。
- `data/all_se2_unsat_certificate.json`：全部 27 個 Farkas／Cayley 區間葉。
- `code/independent_checker.py`：不匯入產生器、SciPy、NumPy 或原 AGPM 原始碼的獨立精確 checker。
- `code/prove_all_se2_unsat.py`：證書產生器；只用精確有理檢查葉的正性，浮點僅用來排序候選 witness。
- `code/independent_lp_crosscheck.py`：獨立的數值 LP 分析（非證明）。
- `tests/test_independent_proof.py`：包含錯誤證書竄改拒絕測試。
- `figures/`：從實際有理輸入重新生成的幾何與覆蓋圖。

最小純標準函式庫驗證命令：

```bash
python code/independent_checker.py
python -m unittest discover -s tests -p 'test_*.py' -v
```

可選完整重建：

```bash
python code/prove_all_se2_unsat.py
python code/independent_checker.py
python code/independent_lp_crosscheck.py
python code/make_figures.py
```

**證據分層**：主結論是數學上的全姿態特定反例，證書由精確有理演算核對；但尚不是 Lean／Coq 內核證明。數值搜尋與圖片僅用於發現與展示，不承擔無限量詞。

---

## 九、給獨立審稿者的最後檢查清單

請優先攻擊以下任何一處，若能找到漏洞，應拒絕此證書而不是修飾文字：

- 被選三面是否真正是原凸包的外側支撐面？
- Farkas 三係數是否全部嚴格正，且向量和精確為零？
- 每條曲線是否弧長真正為 1，反射後是否仍為同一段長？
- Cayley 四張圖表是否真的覆蓋完整 $O(2)$，包含邊界方向？
- 葉集合是否分割完整且不重疊、是否全部在實數閉區間嚴格正？
- 正厚度結論是否使用了合法的 $\|n\|_2\le\|n\|_1$ 上界？
- 從 snap 到浮點凸包的距離界是否在每一個實際頂點上成立？
- 是否將「排除此候選」誤推論成「證明新最優形狀」？（必須拒絕）

**結語：** 一個能被真正交叉驗證的反例，比一個尚未證成的最優性宣告，更能推動自由邊界研究向前。
