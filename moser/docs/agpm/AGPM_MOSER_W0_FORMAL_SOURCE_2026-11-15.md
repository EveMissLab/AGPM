# AGPM × Moser W0｜有限曲線剛體放置的精確幾何證書

**英文題名：** AGPM × Moser W0: Exact Finite Rational Polyline Placement Certificates

**日期：** 2026-11-15  
**版本：** W0 / v0.1  
**系列：** EveMissLab AGPM × AMRAL Moser's Worm Problem  
**研究提議：** Neo.K  
**程式與方法論整理：** GPT-6  
**Canonical source：** 本 UTF-8 Markdown 文件；公式僅使用 `$...$` 與 `$$...$$`  
**證據狀態：** `FINITE_EXACT_WITNESS / INDEPENDENT_PYTHON_RULE_CHECK / NO_GLOBAL_MOSER_PROOF`

## 摘要

本版本將 AGPM-M1 的有理仿射條件式、來源點見證與獨立證書檢查器，接入 Moser 蟲問題的有限模型。輸入為逆時針、嚴格凸、有理頂點多邊形，以及有限條總長**恰為一**的有理頂點折線。對每條折線提供一個由有理參數組成的歐氏等距變換。若所有變換後頂點通過 AGPM-M1 有理見證核查，而且獨立 W0 checker 重建曲線、變換、凸性及面積並接受，則可嚴格推出**所列有限折線**經所列剛體變換後完全位於多邊形內。

本證書不能證明該容器包含**每一條**長度為一的曲線；不能證明 Moser 問題的新上界或下界；不能宣稱 Lean/Coq 形式化驗收。有限測例只是一個更強研究計畫的可信最低層。

## 1. 目標問題與量詞責任

設 $\mathcal C_1$ 為所有可求長且長度為 $1$ 的平面曲線所構成的類，$E(2)$ 為二維歐氏等距變換群。凸版本 Moser 蟲問題研究

$$
\mu_{\mathrm{conv}}=\inf\left\{\operatorname{Area}(K): K\subset\mathbb R^2\text{ 為凸集，}\ \forall\gamma\in\mathcal C_1\ \exists g\in E(2),\ g(\gamma)\subseteq K\right\}.
$$

上式的全稱量詞指向**無限維的曲線集合**。本版只證明如下有限子問題：對特定的 $\gamma_1,\dots,\gamma_m$ 及明示的 $g_1,\dots,g_m$，核查

$$
\forall i\in\{1,\dots,m\},\qquad g_i(\gamma_i)\subseteq K.
$$

即使 $m$ 非常大，有限驗證仍不能把 $\forall i$ 轉成 $\forall\gamma\in\mathcal C_1$。這項量詞缺口是不可透過增加樣本數而消除的證明責任。

## 2. Exact Source Grammar

容器 $K=\operatorname{conv}\{v_0,\dots,v_{n-1}\}$ 以 $3\le n\le16$ 個有理頂點提供；頂點按逆時針次序排列。W0 僅接受嚴格凸多邊形，並在 checker 中驗證

$$
\operatorname{cross}(v_{i+1}-v_i,v_j-v_i)\ge0
$$

對所有邊 $i$ 與頂點 $j$ 成立；同時要求正面積及連續三頂點嚴格左轉，以排除退化輸入。

每條折線 $\gamma$ 以有理頂點 $p_0,\ldots,p_r$ 及逐段正有理長度 $\ell_0,\ldots,\ell_{r-1}$ 輸入。驗證

$$
\ell_i^2=(p_{i+1,x}-p_{i,x})^2+(p_{i+1,y}-p_{i,y})^2,
$$

以及

$$
\sum_{i=0}^{r-1}\ell_i=1.
$$

因此這不是透過浮點取平方根估算曲線長度，而是確認每一段長度已經具備正的有理平方根見證。具有無理段長的曲線可屬於原 Moser 問題，但 **不在 W0 語法內**，不能因 W0 未處理而排除。

等距變換使用有理參數 $a,b,t_x,t_y$ 及 $\varepsilon\in\{-1,+1\}$，要求 $a^2+b^2=1$，定義

$$
T(x,y)=(ax-\varepsilon by+t_x,\ bx+\varepsilon ay+t_y).
$$

其線性部分行列式為 $\varepsilon$，因此 $\varepsilon=+1$ 是旋轉，$\varepsilon=-1$ 是含反射的等距變換。對指定曲線一次選定一個等距變換；本版本**沒有**對所有平移與旋轉進行量詞消元。

## 3. 轉為 AGPM-M1 仿射條件

由逆時針多邊形邊 $v_i=(x_i,y_i)$ 與 $v_{i+1}=v_i+(d_{x,i},d_{y,i})$，產生仿射半平面

$$
d_{y,i}x-d_{x,i}y+d_{x,i}y_i-d_{y,i}x_i\le0.
$$

每一條不等式交給 AGPM-M1 的 `Affine(coeffs, bias, "le")`，再用 `AllOf` 建立合取公式 $P_K(x,y)$。W0 不自行變更 AGPM-M1 規則；它只新增加一個應用層 producer 與一個不引用 W0 producer 的 checker。

對每個變換後頂點 $q=T(p_i)$，建立有理半開小盒

$$
B_q=[q_x-1/4,q_x+1/4)\times[q_y-1/4,q_y+1/4).
$$

用 AGPM-M1 `make_certificate(..., witness=q)` 產生 `WITNESS_PROVED`。獨立 checker 以既有 AGPM-M1 `verify_certificate` 重算該見證是否同時落在 $B_q$ 與 $P_K$ 中。盒的選擇只為確立有限見證的合法來源，**不**聲稱整個盒都位於容器內。

## 4. W0 幾何橋接定理

**定理 W0.1（凸容器之有限折線包含）**

令 $K$ 為凸集，$\gamma$ 為折線，其頂點為 $p_0,\ldots,p_r$。令 $T$ 為歐氏等距變換。若對所有 $i$ 都有 $T(p_i)\in K$，則 $T(\gamma)\subseteq K$。

**證明。** 任取折線上位於第 $i$ 段的點 $z=(1-t)p_i+tp_{i+1}$，其中 $0\le t\le1$。由等距變換的仿射性，

$$
T(z)=(1-t)T(p_i)+tT(p_{i+1}).
$$

根據前提，兩端點皆屬 $K$。根據 $K$ 的凸性，該線性組合也屬 $K$。每段皆如此，故整條折線的變換像均包含於 $K$。證畢。

**推論 W0.2（有限批次包含）。** 對有限條折線，若每條均具備合法等距變換及全部頂點的正確 AGPM-M1 見證，則其所有變換後折線均位於 $K$。此推論仍只涉及輸入列舉的有限條折線。

## 5. 獨立 Checker 的工作範圍

`moser_w0_checker.py` 不引用 `moser_w0_prover.py` 或 W0 幾何 core；其重新計算的義務包括：

- 嚴格驗證 JSON 欄位、整數／字串型別與有理數正典表示，拒絕浮點數。
- 重算多邊形定向、凸性、面積，拒絕凹、多餘共線及退化輸入。
- 重算每段平方長度及總長恰為 1。
- 重算等距變換、變換後頂點與所有半平面包含條件。
- 重建 AGPM-M1 的原始仿射合取，禁止更換成較弱的見證公式。
- 重算每一個 AGPM-M1 見證的來源盒，呼叫原生 `m1_checker.verify_certificate`。
- 檢查證書的 scope、來源雜湊、案例順序、面積與禁止的全域聲稱欄位。

**信任邊界：** Producer 與 Checker 分開實作，但兩者共享基本幾何定義與 AGPM-M1 Python 信任基底。JSON SHA-256 是來源同一性索引，不是數學證明。W0 未接受 Lean 或其他形式系統的獨立定理檢查，因此不得把它標記為完整形式化證明。

## 6. 成立與不成立的主張

允許聲稱：`ACCEPTED_FINITE_PLACEMENTS`；所列有理折線長度精確為 1；所列等距變換合法；所列變換後折線完全包含於輸入凸多邊形；面積是 exact rational。

**禁止聲稱：** `Moser conjecture solved`、`global upper bound improved`、`universal unit-curve covering`、`all continuous curves certified`、`Lean-proved`，以及由對抗搜尋找不到反例推出容器必然普遍覆蓋。

若某條新候選曲線無法以 W0 格式編碼，或給定放置不成立，當前的結果是沒有產生此曲線的正向證書。**這不是「該曲線無法在容器內放置」的全稱否定證書。**

## 7. 環境與原倉庫隔離

AGPM 正典來源：`kakon77777-commits/AGPM`。W0 對 AGPM-M1 的穩定介面 `Affine`、`AllOf`、`RationalBox`、`make_certificate` 與 `verify_certificate` 進行 additive-only 整合。R19 分支與 RH 證書系統保留原樣；不編輯 `paper/`、任何 RH 原件、既有測試與既有證書。

本包可在 Python 3.10+ 標準函式庫運作；目標驗收環境為 Windows Python 3.14.5。若測試尚未在該 Windows 工作樹執行，不得把 Windows 驗收標為完成。

## 8. 首批可重播觀測

內附示例容器為單位正方形，面積 $1$，有限曲線含水平單線、L 型折線、$3$–$4$–$5$ 斜線、鏡射 L 型，以及旋轉垂直線。這些只是用於檢查模組的**刻意簡單的正向測資**，沒有對已知 Moser 界限構成改善。

實驗記錄必須分為三種狀態：

- `LOCAL_CORE_PASS`：W0 exact core 單元測試通過。
- `AGPM_M1_INTEGRATION_PASS`：在實際 AGPM 工作樹中，producer、M1 independent checker 與 W0 checker 全部接受，篡改測試通過。
- `WINDOWS_3145_ACCEPTED`：上述整體流程在指定 Windows Python 3.14.5 工作樹重新驗收。

截至本包生成時，只有第一項能在本次工作環境直接執行；後兩項不得預填為 PASS。

## 結論

W0 的研究意義不在於正方形包含五條曲線，而是把「候選曲線的合法性」「剛體放置」「多邊形包含」「來源正確性」「獨立重播」變成可以互相稽核、互不偷換量詞的幾何證書。對 Moser 蟲問題，任何全域成果都必須從這些有限但可靠的來源責任，再經由另外證成的連續曲線覆蓋、誤差包絡與全稱量詞橋接逐步建立。

> 在無限曲線空間中，有限證書不是終點；它首先是一條不能再偷渡量詞的邊界。
