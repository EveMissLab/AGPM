# AGPM-M7｜連續實數纖維量詞、仿射選擇與可核驗消元

**English:** Continuous Real-Fiber Quantification, Certified Affine Sections, and Exact Limited Elimination  
**版本：** v0.1；2026-11-11  
**研究構想：** Neo.K；**形式化與程式協作：** GPT-6  
**類型：** 可執行受限數學演算法契約；非數學猜想證明；非 Lean / Coq 機械證明  
**來源依賴：** AGPM-01 至 12；M0–M6 既有驗收版本；不得自動修改上述原稿

## 摘要

M6 僅容許末軸在「明示、有限、有理數值集合」內量化。M7 建立另一個獨立的型別：**末軸遍歷整個非空、有界、半開的實數區間**，而來源的前 $d$ 軸仍遍歷連續實數半開超矩形，$2\leq d\leq 5$。量詞的合法性不再來自逐個列舉末軸取值，而來自對有理仿射函數在連續區域上的精確極值、嚴格端點取得判準，以及可由檢查器重新確認的分段仿射選擇函數。

本篇建立五種量詞任務的**充分性證書**：`ALL_PAIR`、`NO_PAIR`、`SOME_PAIR`、`SOME_ALL`、`ALL_SOME`。`NO_PAIR` 另外支援兩條仿射不等式的正權重消元式矛盾證書。對證據不足的輸入必須回報 `UNKNOWN`。M7 不主張任意實數公式的量詞消去、一般非線性約束的可判定性、對無界末軸的覆蓋，也不輸入 RH／GRH 的零點資料。

## 1. 作用域與資料語義

選擇有理半開區間

$$
B=\prod_{i=1}^{d}[l_i,u_i),\qquad l_i,u_i\in\mathbb Q,\qquad l_i<u_i,
$$

及單一連續纖維區間

$$
Y=[a,b),\qquad a,b\in\mathbb Q,\qquad a<b.
$$

其中 $x\in B$ 及 $y\in Y$ 都量化於**實數**，不是取樣網格，也不是僅量化有理數。對數學條件，使用

$$
\Phi(x,y)=G(x)\ \wedge\ \bigwedge_{j=1}^{m}L_j(x,y),
$$

$$
L_j(x,y):\quad \sum_{i=1}^d c_{ji}x_i+d_jy+e_j\ \triangleleft_j\ 0,
\qquad \triangleleft_j\in\{<,\leq\},
$$

其中係數全為有理數，$m\leq20$。$G(x)$ 是沿用 M5–M6 的、**僅依前兩個來源座標**的 M1 公式與 M3 微觀 $\pi$ 環胞聯合條件；其全域包含／空集／來源見證仍必須附 M5 證書。當 $d>2$ 時，其他來源座標可經有理仿射限制耦合，但並未宣稱新的高維原生 $\pi$ 環語義已完成。

**關鍵型別區分：** `fiber_interval:["a","b"]` 代表整個實數區間 $[a,b)$；不得被降格為 `fiber_values` 取樣清單，也不得將其改成 $\mathbb R$、閉區間、機器浮點網格或圓周新增邊界。

## 2. 半開超矩形上的精確仿射端點定理

令

$$
F(z)=q+\sum_{k=1}^{n}w_kz_k,
\qquad z\in D=\prod_{k=1}^{n}[\alpha_k,\beta_k).
$$

其確切下確界與上確界為

$$
\inf_DF=q+\sum_{w_k\geq0}w_k\alpha_k+\sum_{w_k<0}w_k\beta_k,
$$

$$
\sup_DF=q+\sum_{w_k\geq0}w_k\beta_k+\sum_{w_k<0}w_k\alpha_k.
$$

在全體區間非空時，**上確界可取得**當且僅當所有 $w_k\leq0$；**下確界可取得**當且僅當所有 $w_k\geq0$。理由是：對正係數，最大位置位於被排除的右端點；對負係數，最小位置位於被排除的右端點。係數為零的座標不影響取得性。這些判準只針對此固定型別的半開直積域；若換成閉胞、開胞或其他有效域，必須重證。

**命題 M7.1（全域成立判準；已證）。** 對以上非空 $D$：

$$
\forall z\in D:\ F(z)\leq0
\quad\Longleftrightarrow\quad \sup_DF\leq0.
$$

$$
\forall z\in D:\ F(z)<0
\quad\Longleftrightarrow\quad
\bigl(\sup_DF<0\bigr)\ \vee\ \bigl(\sup_DF=0\wedge\neg\operatorname{AttainSup}(F,D)\bigr).
$$

**證明。** 第一式由上確界的定義與 $\leq$ 的封閉性得出；若 $\sup_D F>0$，必有一點大於零。第二式若 $\sup_DF<0$ 顯然成立；若上確界等於零但不取得，則每一點嚴格小於零；若上確界等於零且取得，存在某點等於零，破壞嚴格不等式；若上確界大於零，也有反例。證畢。

**命題 M7.2（整域否決判準；已證）。**

$$
\forall z\in D:\ \neg(F(z)<0)
\quad\Longleftrightarrow\quad \inf_DF\geq0.
$$

$$
\forall z\in D:\ \neg(F(z)\leq0)
\quad\Longleftrightarrow\quad
\bigl(\inf_DF>0\bigr)\ \vee\ \bigl(\inf_DF=0\wedge\neg\operatorname{AttainInf}(F,D)\bigr).
$$

**證明。** 第一式等同 $F(z)\geq0$ 對每一點成立；第二式等同 $F(z)>0$ 對每一點成立，依下確界及取得性對稱論證。證畢。

**端點反例。** 於 $Y=[0,1)$，所有 $y$ 滿足 $y<1$，即使上確界是 $1$；另一方面 $-y<0$ 不對所有 $y$ 成立，因 $y=0$ 可取到。若忽略「上確界有沒有取得」，這兩個案例就容易被混淆。

## 3. 五種量詞任務與證書

| 模式 | 目標邏輯 | 合法證書（充分條件） |
|---|---|---|
| `ALL_PAIR` | $\forall x\in B\ \forall y\in Y:\Phi(x,y)$ | M5 `FULL` 證明 $G$ 在 $B$ 恆成立，且逐條於 $B\times Y$ 依命題 M7.1 驗證 |
| `NO_PAIR` | $\forall x\in B\ \forall y\in Y:\neg\Phi(x,y)$ | M5 `EMPTY` 證明 $G$ 全空；或某一 $L_j$ 在 $B\times Y$ 必假；或兩條 $L_j$ 的合法正權重消元矛盾 |
| `SOME_PAIR` | $\exists x\in B\ \exists y\in Y:\Phi(x,y)$ | 有理 $(x_0,y_0)$ 原始共同見證、M5 `WITNESS` 與逐條精確代入 |
| `SOME_ALL` | $\exists x\in B\ \forall y\in Y:\Phi(x,y)$ | 同一有理 $x_0$ 的 M5 見證，以及所有 $L_j(x_0,y)$ 對整段 $Y$ 恆成立 |
| `ALL_SOME` | $\forall x\in B\ \exists y\in Y:\Phi(x,y)$ | 整個 $B$ 的有限半開胞分割；每個葉胞具有一條已證合法的有理仿射選擇函數 |

五種模式中，`SOME_PAIR` 與 `SOME_ALL` 的有理來源見證是**故意限制**，不宣稱「若真有實數見證就必定找到有理見證」。其餘模式的證書確實對連續實數域而非取樣點成立，但並非對所有可證的情況都能成功產生證書。

## 4. 仿射選擇函數：真正的連續 $\forall x\exists y$ 證書

在某個來源胞 $C\subseteq B$，候選選擇函數為

$$
s(x)=p+\sum_{i=1}^dq_ix_i,
\qquad p,q_i\in\mathbb Q.
$$

對**每個** $x\in C$，必須證明

$$
a\leq s(x)<b,
$$

$$
G(x),\qquad
L_j(x,s(x))\quad\text{對全部 }j\text{ 成立}.
$$

代入後，每條 $L_j$ 仍是有理仿射式；因此可由第二節的確切極值判準檢查。這不是把某些來源點的 $s(x)$ 求出後抽樣，而是在一個有限的證書內同時證明不可數多個來源實數點的有效性。

**命題 M7.3（分段選擇閉合；已證）。** 若 $B$ 被有限個彼此不交且聯集等於 $B$ 的半開子胞 $C_k$ 完整分割，且每個 $C_k$ 都有受前述規則核驗的 $s_k$，則 $\forall x\in B\exists y\in Y:\Phi(x,y)$。

**證明。** 任取 $x\in B$，必由分割性落在某一子胞 $C_k$。令 $y=s_k(x)$，則 $y\in Y$ 且 $\Phi(x,y)$。因 $x$ 任意，得全稱—存在結論。證畢。

**搜尋與證明分離。** `m7_continuum.py` 可以先嘗試常數、限制邊界、兩邊界之中點及有理二分；`m7_checker.py` **不使用**生成器的候選排名與切分路徑選擇演算法，而是獨立重算每個葉胞的源域、仿射選擇與全部限制。搜尋失敗只返回 `UNKNOWN`，不會構成目標命題的否證。

## 5. 受限的兩限制消元證書

設兩條限制對末軸的係數分別為 $c>0$ 與 $d<0$（或符號相反）。以兩個嚴格正的有理權重

$$
\lambda=|d|,\qquad \mu=|c|
$$

組合兩限制，其 $y$ 係數恰相消。若原限制分別為

$$
F_1(x,y)\ \triangleleft_1\ 0,
\qquad F_2(x,y)\ \triangleleft_2\ 0,
$$

則同時滿足兩者者必滿足

$$
\lambda F_1(x,y)+\mu F_2(x,y)\ \triangleleft\ 0,
$$

其中只要任何一個來源限制為嚴格不等式，合成關係即為嚴格不等式；否則為非嚴格式。合成式與 $y$ 無關。若用命題 M7.2 證明合成式在整個 $B$ 必假，就排除了**所有** $y\in Y$ 可能的共同解。

**命題 M7.4（正權重消元的排除可靠性；已證）。** 在上述前提與合成式整域必假的證據下，$B\times Y$ 的聯合滿足集合為空。

**證明。** 假設存在共同解 $(x,y)$，兩條原限制均成立。乘以正權重再相加，合成式必成立，與對此 $x$ 的已證否決矛盾。證畢。

例如 $y\geq1$ 與 $y<1$ 各自可能對整個較大的區間有解，卻不可能同時成立。兩條仿射式相加直接給出 $0<0$ 的矛盾證書。**這是受限二列消元，不是一般多變數線性規劃完整判定器，也不是任意公式的 Fourier–Motzkin 或 CAD 全量實作。**

## 6. Checker 信任邊界

本版新增兩個模組：

- `m7_continuum.py`：不可信候選生成器。決定試哪些常數／仿射截面、切分哪條來源軸及如何尋找局部證書。
- `m7_checker.py`：不引用 M7 producer；對每一份證書重新解析 canonical 有理數、檢查來源維度、核對 `M5` 證明、重建仿射上下確界與取得性、核對每次分裂的精確覆蓋、重新演算消元係數並檢查輸出主張。

獨立性不意味著兩者完全沒有共同信任根：M7 Checker 仍依賴 M5 Checker、M1/M3 canonical 型別及既有的 $\pi$ 有理界。它是一個**分層獨立檢查器**，非從基礎公理起完全隔離的機械形式證明器。

來源／輸出必須恰好符合 schema，拒絕浮點、非法分隔、額外字段、假造來源身份、無限界規格及新增圓周見證。對 `UNKNOWN`，Checker 只承認「未輸出數學結論」；即使回報 `UNRESOLVED_ONLY`，也不代表已證明原問題不可判定。

## 7. 與 M0–M6、環系及舊研究的對接界線

1. 原始 $\pi$ 環域與 M1 公式僅依**前二軸**作用；剩餘來源軸與末軸透過仿射限制耦合。
2. 外環—內環同胚仍屬 **symbolic transport**；不生成未認證的超越數目標座標，也不冒充已核定原生內環微胞索引。
3. M6 有限纖維與 M7 連續纖維是**兩種不同、不能混用的量詞型別**。若要把 M6 有限值選擇合併到 M7，應另證其所需作用域、選擇函數及覆蓋責任。
4. 可表示、可產生證書、可有效搜尋證書、可對全部輸入決定命題，屬四種不同的能力。M7 只建立指定子語言中的部分可核驗證書產生能力。
5. RH／GRH、特定零點矩陣與任何相關預測均不在本版作用域內；只能於獨立應用系列中另接入。

## 8. 可執行驗收與限制

在具 Python 3.10 以上標準函式庫的環境可執行：

```bash
python -m unittest discover -s tests -p 'test_agpm_m*.py' -v
python scripts/run_agpm_m7.py
python scripts/verify_agpm_m7_bundle.py
```

Windows 本地可用 `run_windows_local.bat`。驗證重點包括半開端點（上下確界是否取得）、不相容的連續纖維條件、分段仿射選擇、M5 來源證書核對、證書篡改拒絕與 UNKNOWN。

正式聲明如下：

```text
AGPM_M7_RESTRICTED_CONTINUOUS_REAL_FIBER = IMPLEMENTED_AND_FINITE_TESTED
AGPM_M7_5_QUANTIFIER_MODES = PARTIAL_SOUND_CERTIFICATE_RULES
AGPM_M7_INDEPENDENT_CHECKER = SOURCE_AWARE_RECHECKING
GENERAL_REAL_QUANTIFIER_ELIMINATION = NOT_CLAIMED
UNBOUNDED_REAL_FIBER = NOT_SUPPORTED
NONLINEAR_REAL_FIBER = NOT_SUPPORTED
NATIVE_INNER_PI_MICROCELL_NUMERIC = NOT_CERTIFIED
LEAN_OR_COQ_MECHANICAL_FORMALIZATION = NOT_RUN
RH_OR_GRH_PROOF = FALSE
WINDOWS_PY314_EXTERNAL_LOCAL_VALIDATION = PENDING_USER_REPLAY
GITHUB_ACTIONS = NOT_USED
```

**總結。** M7 將「對每個有限明示纖維」提升到「對整段半開實數區間」的**受限、可核驗推理**，核心不是增加數值樣本，而是為不可數多個合法位置建立可獨立檢查的統一證明條件。
