# AGPM × Moser W3｜有限有理網格曲線字典、精確窮盡證書與全稱誤差橋接

**English title:** AGPM–Moser W3: Exhaustive Rational Curve Dictionaries, Exact Coverage Receipts, and Universal Quantifier Scope

**日期：** 2026-11-15  
**系列：** AGPM × Moser W0–W3  
**研究構想與方向：** Neo.K / EveMissLab  
**數學與工程協作：** OpenAI GPT-6  
**原稿：** 原生 UTF-8 Markdown；數學符號僅使用 `$...$` 與 `$$...$$`  
**證書地位：** `LIMITED_EXECUTABLE_FINITE_NET_AUDIT / ANALYTIC_LEMMA_NOT_LEAN_PROVED`  
**重要聲明：** 未證 Moser 最小面積、未改進文獻上下界；本篇完整示範的凸方形面積為 $9$，比簡單的面積 $4$ 正方形也差，僅用來測試全稱橋接與驗證程序。

## 摘要

W0 建立有理折線與固定剛體放置的有限見證；W1 由仿射參數胞端點及凸性推出該胞的連續參數覆蓋；W2 將每個已認證參考曲線附近的連續擾動管，轉成 AGPM-M1 所核查的支撐半平面餘量。W2 **沒有**對全部長度一的曲線建立有限字典窮盡證書。

本篇 W3 補上一個受限、但可逐項重播的鏈條：

$$
\text{arclength parametrization}
\longrightarrow \text{rational lattice net}
\longrightarrow \text{finite exhaustive path census}
\longrightarrow \text{contracted polygon vertex certificates}
\longrightarrow \text{global inclusion within declared scope}.
$$

第一個完整示範的 `mesh_intervals=2`、`grid_step=1/4`，產生 $1089$ 條保守網格路徑、$81$ 個不重複的頂點；$81$ 份 M1 證書通過，得到面積 $9$ 的非競爭性方形覆蓋。另設置預算不足與指定恆等放置餘量不足兩種案例，讓驗證器確實拒絕假全域結論。

## 1. 命題域與存在量詞

令原始曲線的弧長為一。透過弧長參數化（零速度段可以刪除或重參數化），研究平移歸零後的曲線類：

$$
\mathcal C=\{\gamma:[0,1]\to\mathbb R^2:\gamma(0)=0,\quad
\|\gamma(t)-\gamma(s)\|_2\le |t-s|\}.
$$

$\mathcal C$ 包含弧長恰為一的曲線的歸零參數化，並且也包含某些總長度較短的曲線。因此，在這個更大的集合上得到包含證明，是原單位曲線類的充分條件。

本篇的剛體變換不是全體 $E(2)$ 或全體 $SE(2)$ 的搜尋。證書使用**每條曲線起點平移至原點後的恆等放置**。這是 $SE(2)$ 允許的特殊操作；若它能通過，則不需要任何旋轉或鏡射。然而這條特殊路線失敗，不意味原曲線無法透過其他 $SE(2)$ 或 $E(2)$ 變換置入容器。

特別區分：

- `COARSE_NORMALIZED_CLASS_COVER_CERTIFIED`：在已註明的弧長重參數化與解析誤差引理下，可把有限字典完全窮盡提升為對 $\mathcal C$ 的全稱包含；此示範上界很差。
- `NOT_EXHAUSTED`：只檢查了有限字典的真子集，不允許推出對 $\mathcal C$ 的全稱結論。
- `INSUFFICIENT_IDENTITY_PLACEMENT`：對某些字典點，指定容器內縮後餘量不足；僅否定**這一個證書策略**，並非 Moser 猜想的反例。

## 2. 網格量化與字典定義

固定 $n\in\mathbb N_{>0}$ 與 $q=1/m$，其中 $m\in\mathbb N$；程式資源界限定為 $1\le n\le3$、$2\le m\le8$、最多 $20000$ 條有限路徑。這些是當前**實作預算**，不是一般數學定理的上限。

設定時間節點 $t_i=i/n$。對 $\gamma\in\mathcal C$，逐座標取最接近的 $q\mathbb Z$ 格點，若恰在中點則選用固定的 ties-up 版本：

$$
Q_q(x)=q\left\lfloor x/q+1/2\right\rfloor.
$$

定義 $v_i=(Q_q(\gamma_1(t_i)),Q_q(\gamma_2(t_i)))$，且 $v_0=(0,0)$。逐座標有 $|v_i-\gamma(t_i)|\le q/2$，因此

$$
\|v_i\|_\infty\le i/n+q/2.
$$

對相鄰樣本點，三角不等式給出

$$
\|v_i-v_{i-1}\|_\infty\le 1/n+q.
$$

定義有限字典

$$
\mathcal D_{n,q}=\big\{(v_0,\ldots,v_n):
 v_0=0,\ v_i\in q\mathbb Z^2,
 \|v_i\|_\infty\le i/n+q/2,
 \|v_i-v_{i-1}\|_\infty\le1/n+q\big\}.
$$

所有運算都只需有理數、整數序列枚舉及有限集合。注意：$\mathcal D_{n,q}$ 是**保守外包絡字典**。它可能包含總弧長大於一的折線，不能將每個字典元素當成真實單位蟲形。之所以選用外包絡，是為了確保不會排除某條合法曲線的量化像。

### 命題 2.1：保守字典完備性

對每個 $\gamma\in\mathcal C$，其量化樣本路徑必屬 $\mathcal D_{n,q}$。

**證明。** 起點為零。由 $1$-Lipschitz 性，$\|\gamma(t_i)\|_\infty\le t_i=i/n$ 且相鄰樣本的無窮範數位移不超過 $1/n$。每一個量化座標和原座標相差不超過 $q/2$，因此端點界增加 $q/2$，相鄰差界增加 $q$。所有定義條件成立。證畢。

命題 2.1 是獨立可人工審閱的初等數學引理。Python 枚舉器與檢查器**不構成 Lean/Coq 證明**。

## 3. 任意曲線與量化折線之間的一致逼近

對包含 $\gamma$ 樣本量化點的路徑 $v=(v_0,\ldots,v_n)$，定義在每段時間胞上線性插值的折線 $P_v$。對 $t=t_i+\lambda/n$，$\lambda\in[0,1]$，寫未量化弦線為

$$
L_\gamma(t)=(1-\lambda)\gamma(t_i)+\lambda\gamma(t_{i+1}).
$$

由 $1$-Lipschitz 條件，

$$
\|\gamma(t)-L_\gamma(t)\|_2
\le 2\lambda(1-\lambda)/n
\le 1/(2n).
$$

又因每個端點量化誤差的無窮範數不超過 $q/2$，因此它們的歐氏範數不超過 $q/\sqrt2\le q$。線性插值保留此誤差界，所以

$$
\sup_{0\le t\le1}\|\gamma(t)-P_v(t)\|_2
\le \frac{1}{2n}+q=:\varepsilon_{n,q}.
$$

這與 W2 原稿的保守解析誤差形式一致。**W3 實際示範 $n=2, q=1/4$，因此 $\varepsilon_{2,1/4}=1/2$；W2 先前 $n=128,q=1/256$ 的未窮盡字典，不因 W3 這個較粗網格被證明窮盡而自動補上。**

## 4. 凸容器的精確收縮證書

令 $K$ 為逆時針排列、頂點為有理座標的嚴格凸多邊形。第 $j$ 條有向邊由 $a_j$ 指向 $b_j$，令 $d_j=b_j-a_j$。對任意點 $z$，內部半平面條件為

$$
\operatorname{cross}(d_j,z-a_j)\ge0.
$$

對 $r\ge0$，定義內縮集合 $K\ominus B_\infty(r)$ 的充分且必要半平面條件

$$
\operatorname{cross}(d_j,z-a_j)
\ge r\big(|d_{j,x}|+|d_{j,y}|\big)
\quad\text{for every }j.
$$

確實，對每個 $\|e\|_\infty\le r$，交叉乘積的最差變化量恰為 $-r(|d_{j,x}|+|d_{j,y}|)$。因此若每個折線頂點都在這個內縮集合，凸性推出整條量化折線 $P_v$ 落在內縮集合；若又有 $\sup_t\|\gamma(t)-P_v(t)\|_2\le r$，則 $\gamma(t)\in K$，因為歐氏範數上界蘊含無窮範數上界。

### 命題 4.1：有限字典對全曲線類的充分覆蓋條件

若對 $\mathcal D_{n,q}$ **每一條路徑**的**每一個頂點**都有經核查的內縮集合見證，且內縮半徑 $r\ge\varepsilon_{n,q}$，則每個 $\gamma\in\mathcal C$ 都包含在 $K$ 之中。

**證明。** 由命題 2.1 取得對應路徑 $v\in\mathcal D_{n,q}$。有限證書和凸性推出 $P_v(t)\in K\ominus B_\infty(r)$，由第 3 節誤差引理得 $\|\gamma(t)-P_v(t)\|_\infty\le\varepsilon_{n,q}\le r$，故 $\gamma(t)\in K$。對每個 $\gamma$、每個 $t$ 都成立。證畢。

更完整的運動量詞應是

$$
\forall \gamma\ \exists g\in SE(2)\ \forall t\in[0,1]:g(\gamma(t))\in K.
$$

此處所用的見證可統一選成「把 $\gamma(0)$ 移至原點」的平移，無需其他旋轉。因此成功的完備字典實例可提供一個非最佳的全域包含例子；但固定放置失敗**不代表**一般 $SE(2)$ 運動量詞失敗。

## 5. 嚴格區分的三個可重播示範

所有示範都使用 $n=2$、$q=1/4$、$r=1/2$，且由驗證器從規則重新完整枚舉，共有 $1089$ 條字典路徑、$81$ 個全字典不重複頂點。

| Source ID | 多邊形與面積 | 已處理路徑 | M1 正向證書 | 餘量不足點 | 結論 |
|---|---|---:|---:|---:|---|
| `coarse_complete_square` | $[-3/2,3/2]^2$，面積 $9$ | $1089/1089$ | $81$ | $0$ | `COARSE_NORMALIZED_CLASS_COVER_CERTIFIED` |
| `limited_budget_square` | 同上 | $40/1089$ | $36$ | $0$ | `NOT_EXHAUSTED` |
| `narrow_identity_failure` | $[-1/2,1/2]^2$，面積 $1$ | $1089/1089$ | $1$ | $80$ | `INSUFFICIENT_IDENTITY_PLACEMENT` |

第一個例子的正向結論可以人工直接檢查：字典中每個坐標不超過 $1$，凸方形 $[-3/2,3/2]^2$ 的內縮半徑 $1/2$ 後仍含 $[-1,1]^2$。它得到的面積 $9$ **不是任何有意義的新上界**，因為光是由 $\|\gamma(t)\|_2\le t\le1$ 就立刻可得面積 $4$ 的方形 $[-1,1]^2$ 已經足夠；更成熟的文獻上界還要小得多。

第二個例子嚴格證明「所有已處理的路徑頂點都合格」，但是沒有窮盡字典；因此絕不能使用命題 4.1。

第三個例子只暴露本輪容器與**恆等放置加統一管徑**的證書不夠強。由於字典是外包絡，未通過的點可能來自非單位長度的網格路徑；而且 $\exists g$ 的其他放置未被搜尋，故它完全不是 Moser 原問題的反證。

## 6. 程式化精確窮盡與獨立檢查器

W3 生產者 `moser_w3_prover.py` 只接受明確有限、可計算的 source。在每個胞由 $\lfloor (i/n+q/2)/q\rfloor$ 建立整數座標界，按預先固定的字典序產生路徑。每個時間層用有理位移界過濾。字典過大時**拒絕任務**，不得把截斷寫成窮盡。

收據包括：

1. 規範 UTF-8 JSON 的 source SHA-256；
2. 全字典總數及 SHA-256；
3. 已處理前綴總數及 SHA-256；
4. 不重複頂點數、收縮幾何餘量與逐頂點 M1 見證；
5. 無證點與它們的真正有理餘量；
6. `exhausted` 和 `all_curve_parameters_covered` 分開標註；
7. 嚴格禁止宣稱已找到 Moser 最佳值、反例、競爭性新界或 Lean 機器形式證明。

`moser_w3_checker.py` **不引用 W3 核心枚舉器或生產者**，而是自己由 $n,q$ 重新建構路徑與半平面，重新計算兩種序列摘要、每一個幾何餘量及 M1 證書，拒絕缺少見證、篡改頂點、偽造路徑數和提早升格的全域聲稱。

SHA-256 是內容完整性指紋，**不是數學正確性的替代品**。命題 2.1、4.1 仍需要人工審閱與未來更強的形式化驗證。

## 7. 精確信任邊界

- **已由程式重播的事實：** 受限網格字典的確定性完整枚舉、前綴完整性、凸多邊形內縮餘量、有理 M1 見證、所有證書欄位一致性。
- **數學解析依賴：** 弧長參數化可選 1-Lipschitz 表示、逐座標格點量化界、弦插值誤差界及凸性內縮引理。
- **不成立的推論：** 有限樣本通過就等於完整字典；部分頂點沒有內縮餘量就等於不存在其他剛體放置；一個非最佳普遍覆蓋就等於 Moser 常數已確定。
- **尚未做：** W2 的 $n=128$ 高解析字典全量窮盡、一般 $E(2)/SE(2)$ 連續放置族的充分完備性、面積有競爭力的凸體以及 Lean 核形式證明。

## 8. 從 W3 走向 W4 的正確瓶頸

要讓此系統對 Moser 最佳常數有實質作用，不能只把方形放大。需要一個可證明不漏解的放置編譯器：對每條有效的量化路徑找到某個 $g\in SE(2)$（或宣告的 $E(2)$ 版本），並對連續曲線的 $\varepsilon$ 擾動餘量留出空間。

最終需要分離：

$$
\forall v\in\mathcal D_{n,q}\quad\exists g_v\in G:\quad
 g_v(P_v)+B_\infty(\varepsilon_{n,q})\subseteq K,
$$

以及通過覆蓋引理從每條 $\gamma$ 找到與它的量化路徑一致的 $g_v$。此處 $G$ 的選擇、路徑過度外包絡產生的成本、不同量化胞的邊界一致性，以及連續角度對有理區間證書的處理，都必須獨立給出。單靠在有限角度上找到好的放置仍不足以建立完整的 $\exists g$ 量詞橋接。

## 9. 建議本地驗收與提交策略

父分支為已 Windows 驗收之 W2：`feat/agpm-moser-w2-robust-tubes`。先提交 W2 的新增 13 檔與生成收據，再從該提交建立獨立本地分支 `feat/agpm-moser-w3-finite-net-exhaustion`。

僅新增 W3 的 source / code / tests / scripts / examples / smoke summary，保留 AGPM-M0–M12、W0–W2、RH-R19／R20 既有來源、分支與歷史；不得自動合併或推送。

安裝後在 PowerShell 執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_moser_w3_windows_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM"
```

此腳本先檢查 UTF-8 原稿，再驗 AGPM-M1/W3 匯入，重播 W0–W2 回歸，然後運行 W3 正反測試、生成三組證書及獨立重播收據。Windows 真機結果必須由本地執行後另行簽收；Linux 上的相容性測試不冒充 Windows 驗收。

## 10. 研究結語

有限字典並不自帶全域性；全域性來自三個不可互換的責任：**每個合法曲線都能映射進字典、字典確實完全窮盡，以及每個字典元素都保有足夠的幾何餘量。** W3 先在非競爭性的簡單多邊形中，讓這三個義務可以分別檢查、合併以及反例驅動拒絕。

這是後續研究較小覆蓋面積的一個可重播基礎；不是大猜想已經解決的宣告。

**END OF CANONICAL UTF-8 SOURCE.**
