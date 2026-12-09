# AGPM × Moser × Anchor-Depth R03｜全域排他矛盾證書、有限強迫容量 $\beta(F)$、逃逸長度尺度對偶 $E(K)$ 與非圓形普適上界 $R_{\mathrm{univ}}$

- **研究代號**：`EML-AGPM-MOSER-ADS-R03`
- **基礎規格來源**：`AGPM_Moser_Anchor_Depth_R02_20261123.zip`（`R02/v0.1.0`，原封不動保留於 `research/AGPM_Moser_Anchor_Depth_R02_20261123/`，通過 `code/verify_package.py` 12/12 檔案與 `code/test_r02.py` 20/20 測試）
- **協同模組**：`EML-AGPM-MOSER-ADS-R02`（`moser_ads_r02_*`）與 `EML-AGPM-MOSER-KT-R01`（`moser_kt_r01_*`）
- **父分支**：`feat/agpm-moser-w20-sparse-reroute-execution`（Git `74c5257`）
- **開發分支**：`feat/agpm-moser-kt-r01-kakeya-transfer`（純增量新增，不覆蓋 W0–W20、M13–M28、RH、BSD 與 `main`）
- **日期**：2026-11-23
- **正典格式**：UTF-8／LF Markdown，數學分隔符 `$...$` 與 `$$...$$`
- **獨立驗證收據 SHA-256**：`7fc7069add0a2e5b6b9f53a99539e645e48a84cfe97dcc15519b12a3bb7d39f7`

---

## 1. 對應 R02/v0.1.0 之全域排他義務與誠實邊界

本輪（ADS-R03）在 AGPM 純精確有理架構（`fractions.Fraction`、零浮點、標準函式庫、產生器／獨立檢驗器嚴格隔離）下，把 `AGPM_Moser_Anchor_Depth_R02_20261123.zip` 的雙路全域排他理論（路線 A 有限強迫容量 $\beta(F)$ 與路線 B 逃逸長度尺度對偶 $E(K)$）升級為可獨立重播的精確有理機器證明引擎：

| 義務 ID（對應 R02 論文） | 數學內容 | ADS-R03 實作與驗證狀態 |
| :--- | :--- | :--- |
| `R02 Baseline`（第 3 節） | 單位 L 錨蟲 $T$（面積 $1/8$）、聯合凸包 $T\cup S$（$1/4$）、`RECT`（$1/2$）、緊緻性錨點邊界框 $|y|\le 4A,\,|x-1/2|\le 4A$、縮放不變性 $A(\lambda K)=\lambda^2 A(K)$ | **已完成精確有理重播並經獨立檢驗器認證** |
| `R02-A1`（定理 R02.1 / R02.2） | 對**全部**獨立剛體配置 $(g_1,\dots,g_m)\in SE(2)^m$ 證明無條件有限強迫容量下界 $\alpha_c \ge \beta(F) \ge \beta_{\mathrm{cert}}$，並開立較小凸競爭者之無條件矛盾證書 | **已完成精確有理 5 階強迫階梯（最高達 $\beta(\{S,\text{Broadworm4}\}) > 219/1000 = 0.219$，零開根號、零浮點、全 $SE(2)^2$ 無條件成立），並無條件排除 $K_0$、半徑 $1/4$ 圓盤與 $\mathrm{conv}(T)$** |
| `R02-B1`（定理 R02.4） | 對**全部**緊緻凸體 $K\in\mathscr{K}_c$ 建立形狀無關之全域面積—逃逸長度不等式 $A(K) > c_{\mathrm{lb}}\,E(K)^2$ | **已由路線 A 經縮放對偶直接無條件證得 $A(K) > \frac{219}{1000}\,E(K)^2$（對所有平面緊緻凸體 $K\in\mathscr{K}_c$ 成立），並提供具體凸體的 $E(K)^2$ 精確有理上界** |
| `R02-A0` / 第 7.2 節 | 建構嚴格非圓形且無條件普適（覆蓋全部 $\mathcal{W}_1$）的精確有理凸覆蓋，嚴格打敗半徑 $1/2$ 圓盤（$\pi/4\approx 0.7854$），並作為單調截面族 $K_h$ 的頂部錨點 $K_1$ | **已完成（以 Cauchy 寬度 + 橢圓焦點分段法搭配阿基米德有理下界 $\pi > 223/71$，純初等無條件證得矩形 $R_{\mathrm{univ}}=[-1/2,1/2]\times[-29/100,29/100]$ 面積 $29/50=0.58 < \pi/4$ 覆蓋全部 $\mathcal{W}_1$；並以 $K_1=R_{\mathrm{univ}}$ 建構 8 面體單調族 $K_h$ 與 12 曲線同時放置＋KT-R01 橋接）** |
| 精確 $\alpha_c$ 與匹配界 $\beta(F)=a_*$ | 解出凸 Moser 精確常數或證明 $\beta(F)=A(K_*)$ | **誠實維持 OPEN（`exact_moser_convex_constant_alpha_c_solved = False`、`matching_global_lower_bound_beta_eq_a_star_proved = False`）** |
| 全空間普適性（$h_{\mathrm{cert}}$） | 證明 $K_{h_{\mathrm{cert}}(\Gamma_{12})}$ 覆蓋無限空間 $\mathcal{W}_1$ 全部曲線 | **誠實維持 OPEN（`unconditional_all_W1_universality_at_h_cert_proved = False`）** |
| `R02-U1`（定理 R02.5） | 等號形狀剛性與唯一最優 Moser 形狀分類 | **誠實維持 OPEN（`equality_shape_rigidity_unique_moser_cover_proved = False`）** |
| `R02-NC`（第 7.1 節）與 Lean | 原始非凸 Moser 全域優化與 Lean／Coq 核心形式化 | **誠實維持 OPEN（`nonconvex_moser_global_optimum_proved = False`、`lean_coq_checked = False`）** |

---

## 2. 純精確有理之雙邊無條件夾擊定理

綜合路線 A、路線 B 與非圓形普適上界 $R_{\mathrm{univ}}$，本輪在零浮點、純有理數與標準初等幾何公理下無條件證得：

$$
\frac{219}{1000} \;=\; 0.219 \;<\; \beta\bigl(\{S, \gamma_{\mathrm{broad4}}\}\bigr) \;\le\; \alpha_c \;=\; \inf_{K\in\mathscr{K}_c}\frac{A(K)}{E(K)^2} \;\le\; A(K_{h_*}) \;\le\; A(R_{\mathrm{univ}}) \;=\; \frac{29}{50} \;=\; 0.58 \;<\; \frac{\pi}{4}.
$$

### 2.1 路線 A：零開根號精確有理全 $SE(2)^2$ 強迫下界階梯

對任意凸多邊形 $H = \mathrm{conv}(\gamma)$，其最小方向寬度 $w_{\min}(H)$ 必垂直於某一條邊 $e_j = h_j h_{j+1}$（方向向量 $d_j = h_{j+1}-h_j$），故

$$
w_{\min}(H)^2 \;=\; \min_j \frac{\bigl(\max_k |(h_k - h_j)\times d_j|\bigr)^2}{\|d_j\|_2^2} \;\in\; \mathbb{Q}_{>0}.
$$

任何凸容器 $K$ 若同時包含長度 $1$ 線段 $g_1(S)$（旋轉規範化為 $[-1/2,1/2]\times\{0\}$）與 $g_2(\gamma)$，則 $K$ 在 $y$ 軸上下方各存在與 $g_1(S)$ 共底之不相交三角形，面積總和必 $\ge \frac{1}{2}\,w_y(K) \ge \frac{1}{2}\,w_{\min}(\mathrm{conv}(\gamma))$。因此對**所有** $(g_1,g_2)\in SE(2)^2$ 無條件成立 $\beta(\{S,\gamma\}) \ge \frac{1}{2}\,w_{\min}(\mathrm{conv}(\gamma))$，檢驗器僅需核對純有理不等式 $w_{\min}(H)^2 > (2\beta_{\mathrm{cert}})^2$：

| 強迫曲線族 $F$ | 構造細節 | 精確有理最小寬度認證 $w_{\mathrm{cert}}$ | 無條件全 $SE(2)$ 下界 $\beta_{\mathrm{cert}}(F)$ | 十進位值 |
| :--- | :--- | :---: | :---: | :---: |
| `['V_t1']`（R02 錨點 $T$） | 兩段 $1/2$ 直角折線 | —（單曲線凸包面積） | `1/8` | `0.125000` |
| `['UnitSeg', 'ClosedOct_P1']` | 8 段閉合切圓八邊形（$r_{\mathrm{in}}=3/20$） | `3/10` | `3/20` | `0.150000` |
| `['UnitSeg', 'V_t1']` | 單位線段 + R02 直角錨點 $T$ | `1767/5000`（$w_{\min}^2=1/8$） | `> 1767/10000` | `> 0.176700` |
| `['UnitSeg', 'V_eq_97_56']` | Cayley 精確有理近似正三角形 V（$t=97/56$） | `5432/12545` | `>= 2716/12545` | `>= 0.216501` |
| `['UnitSeg', 'Broadworm4']` | 4 段精確有理寬蟲（長 $11/50, 7/25, 7/25, 11/50$；轉角 $1/8, 22/15, 1/8$） | `> 219/500`（$w_{\min}\approx 0.438004$） | **`> 219/1000`** | **`> 0.219000`** |

由此立即開立定理 R02.2 無條件排他矛盾證書：任何面積 $\le 219/1000$ 之凸體——包含 `narrow` 底部截面 $K_0$（$277/1500 \approx 0.18467$）、`sleek` 底部截面 $K_0$（$479/3000 \approx 0.15967$）、半徑 $1/4$ 圓盤（$\pi/16 < 11/56 \approx 0.19643$）與 $\mathrm{conv}(T)$（$1/8 = 0.125$）——均絕無可能為普適凸容器。

### 2.2 路線 B：全域面積—逃逸長度不等式（定理 R02.4）

對任何 $K\in\mathscr{K}_c$，因所有長度 $\le E(K)$ 的曲線均可置入 $K$（R02 第 4 節），故縮放體 $K/E(K)$ 同時容納 $S$ 與 $\gamma_{\mathrm{broad4}}$，由路線 A 立即無條件證得：

$$
\forall K\in\mathscr{K}_c:\qquad A(K) \;>\; \frac{219}{1000}\,E(K)^2.
$$

### 2.3 非圓形無條件普適覆蓋 $R_{\mathrm{univ}}$ 與微間隙單調族 $K_h$

對任意單位長曲線 $\gamma\in\mathcal{W}_1$，設其兩端點距離為 $d\in[0,1]$：
1. 以直線連接兩端點得周長 $\le 1+d$ 之閉曲線，由 Cauchy 平均寬度公式得 $w_{\min}(\gamma) \le \frac{1+d}{\pi}$。
2. 曲線上任一點到兩端點距離和 $\le 1$，故必落於以兩端點為焦點、長軸為 $1$ 之橢圓內，垂直於端點弦之寬度滿足 $w_{\min}(\gamma) \le \sqrt{1-d^2}$。
3. 在 $d_0 = \frac{9}{11}$ 處分段，僅引用阿基米德有理下界 $\pi > \frac{223}{71}$：
   - $d \le \frac{9}{11} \implies w_{\min}(\gamma) < \frac{1 + 9/11}{223/71} = \frac{1420}{2453} < \frac{29}{50}$；
   - $d \ge \frac{9}{11} \implies w_{\min}(\gamma)^2 \le 1 - \frac{81}{121} = \frac{40}{121} < \left(\frac{29}{50}\right)^2 = \frac{841}{2500}$。

搭配 $\mathrm{diam}(\gamma)\le 1$，任何單位曲線旋轉並置中後必落於矩形 $R_{\mathrm{univ}} = [-1/2, 1/2]\times[-29/100, 29/100]$ 內，其精確面積為 $\frac{29}{50} = 0.58 < \frac{223}{284} < \frac{\pi}{4}$。

更巧合的是，5–12–13 畢氏法向量在 $R_{\mathrm{univ}}$ 四角上的支撐值精確簡化為 $\frac{5}{13}\cdot\frac{1}{2}+\frac{12}{13}\cdot\frac{29}{100} = \frac{299}{650} = \frac{23}{50}$！以此作為 $K_1 = R_{\mathrm{univ}}$ 的 8 面體單調族 $K_h$ 經三組實測設定驗證如下：

| 實例 ID | 截面族 | 無條件內部下界 $h_{\mathrm{lb}}$ | 12 曲線臨界深度 $h_{\mathrm{cert}}(\Gamma_{12})$（瓶頸曲線） | 深度間隙 $h_{\mathrm{cert}} - h_{\mathrm{lb}}$ | 臨界截面面積 $\|K_{h_{\mathrm{cert}}}\|$ | 對 $R_{\mathrm{univ}}$ 比 | KT-R01 橋接聯集 $\|U\|$ | KT-R01 橋接 CS 下界 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `r_univ_narrow_delta_1_16` | `narrow` | `94/165` ($\approx 0.569697$) | `56317067/98852325` ($\approx 0.569709$, `Broadworm4`) | `399/32950775` ($\approx 1.21\times 10^{-5}$) | $\approx 0.425908$ | `73.43%` | $\approx 0.4054$ | $\approx 0.2862$ |
| `r_univ_narrow_delta_1_32` | `narrow` | `94/165` ($\approx 0.569697$) | `56317067/98852325` ($\approx 0.569709$, `Broadworm4`) | `399/32950775` ($\approx 1.21\times 10^{-5}$) | $\approx 0.425908$ | `73.43%` | $\approx 0.2492$ | $\approx 0.1926$ |
| `r_univ_sleek_delta_1_16` | `sleek` | `119/190` ($\approx 0.626316$) | `35647346/56914975` ($\approx 0.626326$, `Broadworm4`) | `63/5991050` ($\approx 1.05\times 10^{-5}$) | $\approx 0.432372$ | `74.55%` | $\approx 0.4170$ | $\approx 0.3031$ |

---

## 3. 獨立驗證與重播指令

```powershell
python .\scripts\run_agpm_moser_ads_r03.py
python .\scripts\verify_agpm_moser_ads_r03.py
python -m unittest discover -s tests -p "test_moser_agpm_ads_r03_*.py" -v
```

`moser_ads_r03_checker.py` 絕不匯入任何 `*_core.py` 或 `*_prover.py` 模組，並對任何竄改 `GUARDS`、偽造阿基米德 $\pi$ 界、膨脹路線 A／B 下界、破壞 $R_{\mathrm{univ}}$ 支撐值、違反 8 道半平面不等式或偏離 KT-R01 橋接座標之證書一律拒絕。
