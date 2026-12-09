# AGPM × Moser × Kakeya Transfer（KT-R01）｜精確有理反向證明引擎與多尺度重疊證書

- **研究代號**：`EML-AGPM-MOSER-KT-R01`
- **父分支**：`feat/agpm-moser-w20-sparse-reroute-execution`（Git `74c5257`）
- **開發分支**：`feat/agpm-moser-kt-r01-kakeya-transfer`（純增量新增，不覆蓋 W0–W20、M13–M28、RH、BSD 與 `main`）
- **日期**：2026-11-23
- **正典格式**：UTF-8／LF Markdown，數學分隔符 `$...$` 與 `$$...$$`
- **原始 R00 封包保留**：`research/AGPM_Moser_Kakeya_Transfer_R00_20261123/`（原封不動通過其 `meta/verify_package.py` 與 `code/test_geometry.py`）

---

## 1. 理論完成範圍與嚴格邊界

本輪（KT-R01）依照 `EML-AGPM-MOSER-KT-R00` 第 8–9 節所定義的「Moser–Kakeya 反向證明引擎」規格，在 AGPM 精確有理數架構（零浮點、純 `fractions.Fraction`、產生器與獨立驗證器嚴格隔離）下實作並驗證完整理論管線：

| 義務 ID | 數學內容 | KT-R01 實作與驗證狀態 |
| :--- | :--- | :--- |
| `KT-R00.1` | 定支點掃掠圓半徑 $R(a)=\max(a, L-a)$ | **已內建精確有理重播並經獨立檢驗器認證** |
| `KT-R00.2` | 有限聯集、重疊乘數、二次矩恆等式與 Cauchy–Schwarz 下界 | **已升級為多曲線去重內切方格精確掃描引擎（支援無權重與去叢加權）** |
| `KT-R00.3` | 統一有限測試族下界轉移為緊緻 Moser 容器下界 | **條件式橋接定理（維持於架構中）** |
| `KT-R00.4` | 單位線段自由旋轉坍縮反例（$|U_\delta| \to 0$） | **已於 $\delta\in\{1/8, 1/16, 1/32\}$ 精確有理實測並認證嚴格單調遞減** |
| `KT-R00.5` | 單條有限長零厚度曲線測度為零 | **解析基礎保留** |
| `KT-R00.6` | 建構精確單位弧長且兩兩非 $SE(2)$ 全同形的測試曲線族 | **已完成（Cayley 有理單位折線家族：V、U、Z、4 段圓弧、向內螺旋，含精確 $SE(2)$ 正規簽章與去重）** |
| `KT-R01.B` | $SE(2)$ 普適端點距離譜分離定理（無開根號精確有理證明） | **已完成並由獨立檢驗器逐對認證** |
| `KT-R01.C` | 無權重 Cauchy–Schwarz 切點叢（tangency bush）障礙與去叢加權 CS 診斷 | **已完成（於對抗性對齊扇形配置上量化證明去叢可嚴格提升 CS 下界）** |
| `KT-R00.7` | 對**全部**獨立 $SE(2)^N$ 放置之尺度均勻非聚集／二次矩上界 | **誠實維持 OPEN（`GUARDS` 強制為 `False`）** |
| `KT-R00.8` | 新的無條件 Moser 正面積下界常數或最優形狀 | **誠實維持 OPEN（`GUARDS` 強制為 `False`）** |
| `KT-R00.9` | Lean／Coq 核心形式化 | **誠實維持 OPEN（`GUARDS` 強制為 `False`）** |

---

## 2. 核心數學構造與精確有理證明

### 2.1 Cayley 精確單位弧長折線與 $SE(2)$ 正規簽章（`KT-R00.6`）

對任意有理參數 $t \in \mathbb{Q}$，Cayley 旋轉給出精確單位向量

$$
u(t) = \left(\frac{1-t^2}{1+t^2},\ \frac{2t}{1+t^2}\right) \in \mathbb{Q}^2, \qquad \|u(t)\|_2^2 = 1.
$$

選取正有理分段長度 $\ell_0, \dots, \ell_{k-1} \in \mathbb{Q}_{>0}$ 使 $\sum_{j=0}^{k-1} \ell_j = 1$，以及轉角參數 $t_0, \dots, t_{k-2} \in \mathbb{Q}$，令 $u_0 = (1,0)$、$u_{j+1} = u_j \cdot u(t_j)$（複數乘法）且 $v_{j+1} = v_j + \ell_j u_j$。則：
- 每個頂點皆為精確有理座標，且每段歐氏長度**精確等於 $\ell_j$**，總弧長**精確等於 $1$**（$\gamma \in \mathcal{C}_1$，無任何浮點或平方根截斷）。
- 作為 $\mathbb{R}^2$ 中的無向點集，兩條非退化折線在保向剛體運動 $SE(2)$ 下全同形，當且僅當其正向分段長度與轉角餘弦／正弦對 $\bigl((\ell_j), (u_j\cdot u_{j+1}, u_j\times u_{j+1})\bigr)$ 與另一條的正向或反向簽章 $\bigl((\ell_{k-1-j}), (c_{k-2-j}, -s_{k-2-j})\bigr)$ 完全一致。

### 2.2 精確歐氏內切方格 $\delta$-厚化（`KT-R00.2` 升級）

對給定尺度 $\delta \in \mathbb{Q}_{>0}$，選取有理半邊長 $h = \frac{7}{10}\delta$。因

$$
2 h^2 = \frac{98}{100}\delta^2 < \delta^2,
$$

任何以放置曲線 $g_i(\gamma_i)$ 上點 $c = (1-\alpha)p_j + \alpha p_{j+1}$（$\alpha\in[0,1]\cap\mathbb{Q}$）為中心、半邊長為 $h$ 的軸對齊有理方格 $B = [c_x - h, c_x + h]\times[c_y - h, c_y + h]$，其內任意點到 $c$ 的歐氏距離至多 $\sqrt{2}h < \delta$，因此嚴格滿足

$$
E_i = \bigcup_{b \in \mathcal{B}_i} b \subseteq N_\delta\bigl(g_i(\gamma_i)\bigr).
$$

利用座標壓縮網格對每一基本格計算**相異曲線覆蓋數** $m(x) = \sum_{i=1}^N \mathbf{1}_{E_i}(x)$（同一曲線內重疊方格絕不重複計數），精確驗證：

$$
S = \sum_{i=1}^N |E_i|,\quad |U| = S - E_{\text{excess}},\quad Q = S + 2\sum_{i<j}|E_i\cap E_j|,\quad |U_\delta(g)| \ge |U| \ge \frac{S^2}{Q}.
$$

### 2.3 $SE(2)$ 普適端點距離譜分離定理（`KT-R01.B`）

設 $\gamma_i, \gamma_j \in \mathcal{C}_1$ 的端點歐氏距離分別為 $d_i, d_j$（其平方 $d_i^2, d_j^2 \in \mathbb{Q}_{\ge 0}$）。令 $a = \max(d_i^2, d_j^2), b = \min(d_i^2, d_j^2), g = 2\delta > 0$。若純有理不等式

$$
a - b - g^2 > 0 \quad \text{且} \quad (a - b - g^2)^2 > 4 g^2 b
$$

成立，則 $|d_i - d_j| > 2\delta$。由三角不等式與剛體運動保距性，對**任意** $g_i, g_j \in SE(2)$，$g_i(\gamma_i)$ 與 $g_j(\gamma_j)$ 的兩對端點**不可能**同時互在 $\delta$ 鄰域內。

### 2.4 切點叢障礙與去叢加權 Cauchy–Schwarz（`KT-R01.C`）

對任何有理排除框 $B_{\mathrm{exc}}$，令 $w(x) = \mathbf{1}_{x \notin B_{\mathrm{exc}}}$，則

$$
|U_\delta(g)| \ge |U| \ge |U_w| \ge \frac{S_w^2}{Q_w}.
$$

對固定 1 參數曲率族或對齊首臂的 V 字折線扇形，無權重二次矩 $Q = \int m^2$ 會被共用首臂／頂點叢（高乘數 $m \approx N$）主導而使 $S^2/Q$ 嚴重低估真實聯集面積 $|U|$。透過在對齊首臂區域實施精確有理去叢（`excision_box`），實測證書清楚展示：

| 實例（`adversarial_arm0_aligned_fan`） | 曲線數 | $SE(2)$ 普適端點分離對 | 精確內切聯集 $|U|$ | 無權重 CS $S^2/Q$ | 去叢加權 CS $S_w^2/Q_w$ | 增益比 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `v_fan_4_delta_1_16` ($\delta=1/16$) | 4 | `5/6` | `123/800` ($\approx 0.1538$) | `64827/639200` ($\approx 0.1014$) | `288463/2816000` ($\approx 0.1024$) | `671959/665280` ($>1$) |
| `v_fan_4_delta_1_32` ($\delta=1/32$) | 4 | `5/6` | `13477/230400` ($\approx 0.0585$) | `3651921/96582400` ($\approx 0.0378$) | `1399489/36546560` ($\approx 0.0383$) | `12751895/12591432` ($>1$) |
| `mixed_8_delta_1_16` ($\delta=1/16$) | 8 | `22/28` | `9221971/36000000` ($\approx 0.2562$) | `123238286631/817841000000` ($\approx 0.1507$) | `57547744956529/396516544000000` ($\approx 0.1451$) | `0.9631`（過度切除較短 3/4 段首臂之對照診斷） |

---

## 3. 獨立驗證與重播指令

```powershell
python .\scripts\run_agpm_moser_kt_r01.py
python .\scripts\verify_agpm_moser_kt_r01.py
python -m pytest tests/test_moser_agpm_kt_r01_core.py tests/test_moser_agpm_kt_r01_integration.py -v
```

`moser_kt_r01_checker.py` 絕不匯入 `moser_kt_r01_core.py` 或 `moser_kt_r01_prover.py`，並對任何竄改弧長、偽造全同形去重、違反 $2h^2\le\delta^2$、偽造重疊數值或超額宣稱 `GUARDS` 之證書一律拒絕。
