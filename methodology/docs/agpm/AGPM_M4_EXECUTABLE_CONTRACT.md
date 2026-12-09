# AGPM-M4｜格網、微觀 π 環胞與多中心條件域的聯合證明演算

**English title:** AGPM-M4 — Proof-Carrying Joint Grid–Microcell Constraint Calculus  
**Project:** π 環域與無界象限矩陣：幾何代數證明方法論（AGPM）  
**Version:** M4 v0.1 / 2026-11-11 / Offline reference  
**研究構想：** Neo.K  
**工程實作與數學檢查：** GPT-6  
**Status:** `BOUNDED_REFERENCE_TESTED / FORMAL_LEAN_PROOF_NOT_RUN / NO_RH_OR_GRH_CLAIM`  
**Upstream baseline:** AGPM-M0 → M1 → M2 → M3；預計以 `feat/agpm-m3-microcell-intersections` 派生離線 M4 分支  
**Canonical source:** UTF-8 Markdown；數學只使用 `$...$` 與 `$$...$$`  
**研究邊界：** 本文件研究通用幾何演算法；不載入特定未解猜想、零點資料、Riemann ζ 函數或 Dirichlet L 函數。

## 摘要

AGPM-M4 將前三輪分別建立的幾何對象真正組成**同一個原始賦值域的條件演算**：在二維實數空間 $V=\mathbb R^2$，以半開有理格子 $Q$、M1 受限公式 $\varphi$、M3 微觀 π 環胞 $C_1,\ldots,C_k$ 定義目標集合

$$
J=Q\cap S_\varphi\cap\bigcap_{i=1}^{k} C_i.
$$

M4 產生三種積極證明：$J=\varnothing$ 的排除證書、$Q\subseteq S_\varphi\cap\bigcap_i C_i$ 的全格包含證書，以及帶有有理來源點 $w\in J$ 的存在證書。若上述規則無法完成證明，輸出 `UNKNOWN`。另一個受限功能是將**已經在來源平面取得的集合命題**以指定徑向同胚 $H$ **符號搬運**到有界開圓盤；既不計算未認證的超越座標，也不宣稱原生內環微胞索引已由外環微胞號自動給出。

M4 的最重要能力不是增加一個色塊，而是提供**混合證明**：公式與微環單獨在大格中可能均有解，但經必要 Band 約束縮域或二分切格，每個子域能依不同理由被排除，進而得到整個共同集合為空。獨立 `m4_checker.py` 不導入 M4 產生器模組；它重新解釋線性區域、方向不等式、半開格距與 π 有理包絡，並分別請 M1／M3 既有獨立檢查器核對來源證書。

本文只在**明確限制的語義及既有檢查器可信假設下**給出可靠性紙面論證；Python 回歸測試不能取代 Lean、Coq 或另一獨立定理證明器的核驗。

## 1. 來源與目標集合

令 $Q\subseteq\mathbb R^2$ 是有限有理半開矩形，並令 $\varphi$ 屬 AGPM-M1 的受限語法：`Band`、`Affine`、`OuterPi`、`InnerPi`、`AllOf`、`AnyOf`、`Negate`。每個 $C_i$ 必須是 AGPM-M3 的 `CENTER_POINT` 或 `PI_MICRO`，後者指定中心、外環索引、徑向細分索引及有理 L1 投影方向細分索引。

在所有正面結論中，原始賦值保持為同一個來源點 $x\in\mathbb R^2$；格號、環號、方向號及目標環內象徵位置只是附加標籤，不得代替來源成員資格。

請注意：M3 使用的方向座標是正規化 L1 projective chart，而非 $\theta/(2\pi)$ 的等角扇形座標。將前者的索引直接稱為等角索引在本契約下屬於錯誤。

### 1.1 類型與執行預算

| 型別或約束 | M4 v0.1 的規格 |
|---|---|
| 來源賦值 | $\mathbb R^2$ 的有理可輸入點；全胞斷言仍對整個實數胞成立 |
| 格子 | 2D、半開、由 M2 相同的基準／步距／層級／格號得到 |
| 格網層級 | $0\le m\le40$，格號絕對值不超過 $10^9$ |
| 微環胞 | 每個來源任務 $1$ 至 $8$ 個，沿用 M3 的原有限索引預算 |
| Machin π 證書精度 | $1\le t\le32$，使用有理上下界 |
| 混合二分深度 | $0\le d\le4$；證書檢查節點最多 63 |
| 原始分數 | `Fraction` 且分子分母均不超過 512 bits |
| 正面結論 | `EMPTY_PROVED`、`FULL_PROVED`、`WITNESS_PROVED` |
| 證據不足 | `UNKNOWN`，檢查器只能回覆 `UNRESOLVED_ONLY` |
| 目標有界內環 | 僅對來源集合之 $H$-image 建立符號式命題 |

預算是**可執行參照實作的限制**，不是對無限格網或無限環系的數學上界；不得將有限預算或有限重播誤稱為已覆蓋所有環號。

## 2. 有理的微環—格子交域判準

### 2.1 徑向半開微胞

M3 對任一 `PI_MICRO` 給出有理殼係數 $a,b$，其來源徑向條件為

$$
 a\pi\le\|x-c\|<b\pi,\qquad 0\le a<b.
$$

令 $Q$ 的**閉包**對中心 $c$ 的平方距離下界、上界分別為 $d_-^2,d_+^2$，Machin 的確定性有理包絡滿足 $p_-<\pi<p_+$。可合法推出

$$
 d_+^2<(a p_-)^2\quad\Longrightarrow\quad Q\cap C_i=\varnothing,
$$

或

$$
 d_-^2\ge(b p_+)^2\quad\Longrightarrow\quad Q\cap C_i=\varnothing.
$$

反之，若

$$
 d_-^2\ge(a p_+)^2,\quad d_+^2<(b p_-)^2,
$$

則所有 $Q$ 的點符合所需徑向不等式，但還需核對方向區間。由於微環一律排除圓心，M4 的全胞包含規則另外要求 $d_-^2>0$；當閉包距離界是零時，**保守地保持未知**，不聲稱整格包含。

### 2.2 方向的有理線性化

對非中心點定義 $u,v$ 為所在象限的非負旋轉座標，要求 $u>0$、$v\ge0$。在第 $q$ 象限（$q=0,1,2,3$），M3 的有理 L1 方向座標為

$$
 t=\frac{q}{4}+\frac{v}{4(u+v)}.
$$

若所需方向胞在第 $q$ 象限的局部界為 $0\le A<B\le1$，則

$$
 A\le\frac{v}{u+v}<B
$$

等價於以下兩個線性不等式：

$$
(1-A)v-Au\ge0,\qquad(1-B)v-Bu<0.
$$

四項必要約束為 $u>0$、$v\ge0$、上式左端 $\ge0$、右端 $<0$。M4 對每條線性式以有理矩形的閉包極值給出保守上下界。若某一項必要約束在整個 $Q$ 上不可能成立，該象限片段就被排除；**當全部可能象限片段都被排除時**，方向交集為空。

這不是把方向改用近似的三角函數，而是利用 M3 原生有理投影方向的精確代數關係。端點的嚴格／非嚴格比較不互換。若同一方向胞跨兩個或更多象限，必須分開檢查所有片段，不得僅抽取第一象限代替整個胞。

### 2.3 中心點是不同型別

`CENTER_POINT` 只包含自己的中心 $c$；當 $c\notin Q$ 時，可立即排除。若 $c\in Q$，且 M1 可核查見證 $c\models\neg\varphi$，則

$$
Q\cap S_\varphi\cap\{c\}=\varnothing.
$$

M4 將此記為 `CENTER_FORMULA_FALSE`。對於非空的連續矩形，單一點胞不可能覆蓋全格，因此 `CENTER_POINT` 不能產生無根據的 `FULL_PROVED`。

## 3. 聯合條件域的有效規則

以下規則皆以來源平面上的**相同賦值**為共同作用域。

### 3.1 原公式排除 `SOURCE_FORMULA_EMPTY`

若 M1 獨立 checker 接受 $Q\cap S_\varphi=\varnothing$，則自動有 $J=\varnothing$。任何被用作這一證明的 M1 證書，都必須在 checker 中重新核對公式、格子及 π 精度。

### 3.2 多微胞全域排除 `M3_GLOBAL_EMPTY`

若 M3 獨立 checker 接受 $\bigcap_i C_i=\varnothing$，則與任意 $Q$、$S_\varphi$ 相交仍為空。這涵蓋三中心的凸權重距離變異數空交證書，不會將「兩兩相交」誤用為「三者有共同交點」。

### 3.3 必要 Band 縮域 `RESTRICT_BANDS_MICRO_EMPTY`

若公式 $\varphi$ 的合取路徑包含若干 `Band` 原子條件，則所有滿足 $\varphi$ 的賦值必滿足這些必要條件。以這批 `Band` 與 $Q$ 相交得到 $Q'$，必有

$$
Q\cap S_\varphi\subseteq Q'.
$$

若 $Q'=\varnothing$，即得原公式與 $Q$ 的空交；若 $Q'\cap C_j=\varnothing$，則 $J=\varnothing$。

**重要限制**：`AnyOf` 底下的 `Band` 不能偷當成整個公式的必要條件；`Negate` 底下的 `Band` 也不能當成正面必備限制。M4 僅沿著 `AllOf` 向下蒐集、並核對 `Band` 葉節點；其他分支不做不可靠的縮域。

### 3.4 有限切格 `SPLIT_EMPTY`

對來源半開格子 $Q$ 沿某條軸使用有理切點 $s$，產生互斥且聯集恰為原格的 $Q_L,Q_R$。若分別取得

$$
Q_L\cap S_\varphi\cap\bigcap_iC_i=\varnothing,
$$

$$
Q_R\cap S_\varphi\cap\bigcap_iC_i=\varnothing,
$$

則由集合分配律推出 $J=\varnothing$。兩個子格可使用**不同排除理由**。Checker 會重建切點、兩個子格及其證書，拒絕只核對一個子格或以重疊／有缺口的分割冒充全覆蓋。

### 3.5 同一來源見證 `SAME_SOURCE_POINT`

對有理點 $w$，M1 checker 須接受 $w\in Q\cap S_\varphi$，而 M3 checker 須接受同**一個**點 $w\in\bigcap_i C_i$。M4 還會核對兩份證書的來源、公式、胞列表及 π 精度完全一致，再接受 $w\in J$。不能用兩個不同來源點即使它們投影到同一環位置，來冒充共同見證。

### 3.6 全格包含 `SOURCE_AND_ALL_MICRO_FULL`

M1 須先證明 $Q\subseteq S_\varphi$，然後 M4 逐個透過徑向保守界與方向保守界，證明 $Q\subseteq C_i$。所有微胞皆成立才可宣告

$$
Q\subseteq S_\varphi\cap\bigcap_i C_i.
$$

即使這是一個 `FULL` 證書，也不需宣稱使用者已經存取了全部無限實數點；正當性來自已列明的有限符號不等式及全胞包含推理。

## 4. 可靠性命題（紙面、條件式）

**命題 4.1（聯合證書可靠性）**。若：（i）M1 與 M3 獨立檢查器對其聲稱的來源語義皆可靠；（ii）M0 的 π 有理包絡正確；（iii）M4 的線性極值、徑向包絡、合取縮域及半開分割規則按本篇的定義實施；（iv）證書作用域均為相同的 $\mathbb R^2$ 來源賦值域，則 M4 checker 接受的 `EMPTY_PROVED`、`FULL_PROVED`、`WITNESS_PROVED` 對相應集合命題為真。

**證明。** 對 `EMPTY` 證書樹進行結構歸納。各葉規則分別由 M1／M3 已驗證來源證書、必要條件收縮、線性／徑向保守排除或中心否定見證直接推出局部空集。內部 `SPLIT_EMPTY` 節點因兩子格構成父格的精確分割，且各子格皆已歸納取得空集，故父格也為空。對 `FULL`，M1 給出全格公式真值，微胞保守充分條件逐個給出全格成員資格，故其合取全格成立。對 `WITNESS`，兩個獨立來源檢查器均在同一有理點上接受各自條件，且該點屬於格子，故該點屬聯合域。證畢。

此命題沒有說明所有非空集合都能找到有理見證，也沒有證明程序對任何問題都能停機並給出積極證書。`UNKNOWN` 在此僅代表當前證據不足。

## 5. 有界內環的符號搬運與禁止事項

設 $H_{c,R}:\mathbb R^2\to D^\circ(c,R)$ 為前篇指定的徑向同胚。已在來源域正確取得之 $J$ 的空集、非空或全格包含關係，可透過 $H$ 的**雙射性**變成關於 $H[J]$ 的相應集合命題。M4 在證書中保留 `target_center` 與 `target_radius`，並固定使用

`SYMBOLIC_H(Q_INTERSECT_FORMULA_INTERSECT_MICROCELLS)`。

這只表示既有紙面同胚引理下的數學符號映像，**沒有**在 Python 中計算 $H(w)$ 的超越座標，也**沒有**用相同微觀環號聲稱新原生內環微胞必與外環相等。

新增的閉圓盤外圓周不在 $H$ 的像中，故不得作為來源點見證；證書裡的 `native_inner_micro_index` 固定為 `NOT_CERTIFIED`，`numeric_target_coordinates` 必須為 `null`，`added_boundary_witness` 必須為 `false`。

徑向同胚的數學引理在 AGPM 方法論原稿提供紙面證明，本輪**未完成 Lean/Coq 機械形式化**。

## 6. 完整性、可判定性與計算效率之界線

M4 檢查器對受限證書有可靠性要求，但**不聲稱**對所有輸入可完成排除／存在／全格包含的決定。有限二分、π 包絡的有限精度與 M1 受限公式語言，均可能造成 `UNKNOWN`。更進一步，若真實解僅含無理座標，採有理來源見證的模式不保證一定找到見證；這不代表該集合空。

本輪的單元測試、隨機有理點抽樣與固定測試集重播，都是有限回歸與軟體一致性檢查，而不是數學證明。Checker 雖不導入 M4 產生器，但 M1、M3 checker 與 Machin 界仍是共同的可信依賴，需要日後獨立形式審核。

本版亦沒有與 SMT、CAD、區間算術等成熟後端做公平基準；不能從「某個案例切格數少」推導出普遍速度優勢，更不能對任何未解猜想作出新的證明聲稱。

## 7. 模組、重播與拒絕清單

| 路徑 | 角色 |
|---|---|
| `src/eml_t2a/agpm/m4_joint.py` | 候選證書產生器、來源縮域、切格與微胞保守判準 |
| `src/eml_t2a/agpm/m4_checker.py` | 獨立重算 M4 幾何規則，交叉核對 M1／M3 來源證書 |
| `tests/test_agpm_m4.py` | 受限正例、反例、來源綁定、篡改與有理隨機樣本測試 |
| `scripts/run_agpm_m4.py` | 可重播的固定 M4 案例生成器 |
| `scripts/verify_agpm_m4_bundle.py` | 獨立重播及收據審查 |
| `evidence/AGPM_M4_REFERENCE_REPLAY.json` | M4 26 筆固定案例及 expected verdict |
| `run_windows_local.bat` | M0～M4 在 Windows 完全離線執行 |
| `SHA256_MANIFEST.json` | ZIP 內檔案完整性核對（非作者身分憑證） |

實作明確拒絕：來源公式、格號、微胞列表或 π 精度被篡改後仍冒用舊證書；混用不同原始點的見證；僅靠粗格重疊推導共同解；把 `UNKNOWN` 改為已證結論；把 L1 方向號聲稱為等角；對有界內環自行填入超越數座標／原生微胞號／新增邊界見證。

## 8. 與 AGPM 正典及後續研究的關係

本篇從 AGPM-01 至 AGPM-12 導出的最低要求是：任何幾何交域操作，必須附帶**來源賦值、正確的集合運算方向、精確端點與可回譯的證書**。M4 的 `J` 是具體且可檢驗的跨表示聯合條件域，不是單純把兩張幾何圖疊起來。

接下來可考慮增加：在有限子問題上更具體的多項式／超越函數安全包絡、可證不變量、量詞投影時的纖維來源欄位，以及外環—內環更細的曲率／相位接口。每項擴充均須重述來源語義及失真條件，不能因 M4 某些局部判準已證就宣稱整個新系統通用完備。

**結論：** AGPM-M4 將原生幾何從「位置與環域」推進到「跨條件域、跨分割、跨來源證書的可核驗聯合推理」。這個進展的證據不是圖像變得更複雜，而是能明確指出每個被排除區域的理由，以及來源與符號搬運究竟保留了哪些數學關係。
