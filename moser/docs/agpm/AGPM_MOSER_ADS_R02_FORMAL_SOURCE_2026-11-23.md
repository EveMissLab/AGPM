# AGPM × Moser × Anchor-Depth Critical Sections（ADS-R02）｜精確有理單調凸截面族、無條件內部下界與 KT-R01 協同橋接

- **研究代號**：`EML-AGPM-MOSER-ADS-R02`
- **基礎規格來源**：`EML-AGPM-MOSER-ADS-R01`（`research/AGPM_Moser_Anchor_Depth_R01_20261123/`，原封不動保留並通過 `code/verify_package.py` 16/16 檔案與 `tests/test_r01.py` 31/31 測試）
- **協同模組**：`EML-AGPM-MOSER-KT-R01`（`src/eml_t2a/agpm/moser_kt_r01_*`）
- **父分支**：`feat/agpm-moser-w20-sparse-reroute-execution`（Git `74c5257`）
- **開發分支**：`feat/agpm-moser-kt-r01-kakeya-transfer`（純增量新增，不覆蓋 W0–W20、M13–M28、RH、BSD 與 `main`）
- **日期**：2026-11-23
- **正典格式**：UTF-8／LF Markdown，數學分隔符 `$...$` 與 `$$...$$`
- **獨立驗證收據 SHA-256**：`3d8e4589a68e798ecb696e45414a93fb08d2659cc6bae84c090924adcd224fdf`

---

## 1. 理論推進與嚴格義務邊界

本輪（ADS-R02）在 AGPM 純精確有理數架構（`fractions.Fraction`、零浮點、標準函式庫、產生器／獨立檢驗器嚴格隔離）下，將 `EML-AGPM-MOSER-ADS-R01` 的錨圓—外圓深度抬升理論與 `KT-R01` 精確 Cayley 單位長折線重疊引擎直接結合：

| 義務 ID | 數學內容 | ADS-R02 實作與驗證狀態 |
| :--- | :--- | :--- |
| `ADS-1`（R01.1–R01.3 / Helly / R01.A） | 圓台截面 $r(h)=(1+h)/2$、體積係數 $7/12$、嵌套正方形重疊恆等式（$U=4, S=29/4, E=13/4, Q=63/4, \mathrm{CS}=841/252$）、一維 Helly 區間交與非區間三集合反例、反例 R01.A | **已完成精確有理重播並經獨立檢驗器認證** |
| `ADS-2`（R01.4–R01.6） | 建構非圓形、Hausdorff 連續、嚴格單調嵌套之精確有理 8 面體凸截面族 $K_h$（$h\in[0,1]$），並使 $K_1$ 無條件包含半徑 $1/2$ 之普適錨圓 $D_0$ | **已完成兩組畢氏 5–12–13 精確有理截面族（`narrow` / `balanced`）；因 $K_{h_1}\subseteq K_{h_2}$，可行高度集 $H_\gamma=[h_{\min}(\gamma),1]$ 對所有 $\gamma\in\mathcal{W}_1$ 無條件為非空閉區間，且 $1\in H_*$** |
| `ADS-2+`（無條件內部下界 $h_*>0$） | 在無需任何外部浮點邊界下，以純精確有理幾何證明 $0 < h_{\mathrm{lb}} \le h_* \le 1$ | **已完成（構造精確閉合周長 1 畢氏切圓八邊形 $\gamma_{\mathrm{oct}}\in\mathcal{W}_1$，其精確內切圓半徑 $r_{\mathrm{in}}=3/20$，對所有 $SE(2)$ 均保證寬度 $\ge 3/10$，證得 `narrow`: $h_*\ge 1/15$、`balanced`: $h_*\ge 1/36$，且在 $\gamma_{\mathrm{oct}}$ 上精確取等！）** |
| `ADS-3/4`（有限代表族臨界截面與 KT-R01 橋接） | 將 10 條兩兩非 $SE(2)$ 全同形之精確單位長曲線 $\Gamma$（`UnitSeg` + 8 條 `KT-R01` 曲線 + `ClosedOct_P1`）同時以精確 Cayley 旋轉與 3 變數精確有理 LP 最佳平移置入 $K_{h_{\mathrm{cert}}(\Gamma)}$，並在同一批放置座標上執行 KT-R01 精確內切方格 $\delta$-厚化與重疊下界認證 | **已完成（全部 10 條曲線逐條通過 8 道精確半平面不等式認證，並完整驗證 KT-R01 橋接重疊與多尺度 $\rho$-網格聚集指標）** |
| `ADS-3` 全空間版 | 證明 $K_{h_{\mathrm{cert}}(\Gamma)}$ 對**全部**無限多條曲線 $\gamma\in\mathcal{W}_1$ 皆具普適覆蓋性（$h_* = h_{\mathrm{cert}}(\Gamma)$） | **誠實維持 OPEN（`GUARDS['unconditional_all_W1_universality_at_h_cert_proved'] = False`）** |
| `ADS-5` | 截面族逼近完備性（$\inf_F \mathrm{Area}(K_{h_*(F)}) = \alpha_{\mathrm{conv}}$） | **誠實維持 OPEN（`GUARDS['approximation_completeness_for_alpha_conv_proved'] = False`）** |
| `ADS-6` | Moser 蟲問題全域最優面積常數、最優形狀與 Lean／Coq 核心形式化 | **誠實維持 OPEN（`moser_global_optimum_proved = False`、`lean_coq_checked = False`）** |

---

## 2. 核心精確有理構造與定理

### 2.1 畢氏 5–12–13 單調凸截面族 $K_h$

取 8 條精確單位法向量（滿足 $\|u_k\|_2^2 = 1$ 且中心對稱 $u_{k+4} = -u_k$）：

$$
u_k \in \left\{(\pm 1, 0),\ (0, \pm 1),\ \left(\pm\tfrac{5}{13}, \pm\tfrac{12}{13}\right)\right\}.
$$

定義線性支撐函數

$$
s_h(u_k) = (1 - h)\,s_0(u_k) + h\,s_1(u_k), \qquad h \in [0, 1],
$$

其中 $s_1(u_k) = \frac{1}{2}$ 對全部 $k=0,\dots,7$ 成立，而底部截面 $K_0$ 為非圓形狹長中心對稱八邊形：
- **`pythagorean_5_12_13_narrow`**：$s_0 = (\frac{1}{2}, \frac{1}{5}, \frac{1}{8}, \frac{1}{5}, \frac{1}{2}, \frac{1}{5}, \frac{1}{8}, \frac{1}{5})$，面積 $|K_0| = \frac{277}{1500} \approx 0.18467$。
- **`pythagorean_5_12_13_balanced`**：$s_0 = (\frac{1}{2}, \frac{11}{50}, \frac{7}{50}, \frac{11}{50}, \frac{1}{2}, \frac{11}{50}, \frac{7}{50}, \frac{11}{50})$，面積 $|K_0| = \frac{1387}{6250} = 0.22192$。

由此直接且無條件得到三項關鍵幾何性質：
1. **錨圓普適性（$1 \in H_*$）**：因 $s_1(u_k) = \frac{1}{2}$，對所有 $\|x\|_2 \le \frac{1}{2}$ 皆有 $u_k\cdot x \le \frac{1}{2}$，故半徑 $\frac{1}{2}$ 的普適錨圓 $D_0 \subset K_1$，其中 $|K_1| = \frac{13}{15} \approx 0.86667$（略大於 $|D_0| = \frac{\pi}{4} \approx 0.78540$）。
2. **單調嵌套與閉區間性質（R01.5a / R01.6）**：因 $0 < s_0(u_k) \le s_1(u_k)$，對任何 $0 \le h_1 \le h_2 \le 1$ 有 $K_{h_1}\subseteq K_{h_2}$，故對每條 $\gamma\in\mathcal{W}_1$，其可行高度集 $H_\gamma = \{h\in[0,1] : \exists g\in SE(2),\, g(\gamma)\subseteq K_h\}$ 必為非空閉區間 $[h_{\min}(\gamma), 1]$，且全域臨界高度 $h_* = \sup_{\gamma\in\mathcal{W}_1} h_{\min}(\gamma) \in [0, 1]$ 必然存在並滿足 $K_{h_*}$ 普適。
3. **Hausdorff 連續性**：支撐函數對 $h$ 具精確有理 Lipschitz 常數 $L = \max_k (s_1(u_k) - s_0(u_k))$（`narrow`: $3/8$；`balanced`: $9/25$）。

### 2.2 精確閉合切圓八邊形 $\gamma_{\mathrm{oct}}$ 與無條件內部下界 $h_* \ge h_{\mathrm{lb}} > 0$

以 8 段精確長度 $\frac{1}{8}$、Cayley 轉角序列 $(t_0,\dots,t_6) = (\frac{1}{2}, \frac{1}{3}, \frac{1}{2}, \frac{1}{3}, \frac{1}{2}, \frac{1}{3}, \frac{1}{2})$ 建構閉合曲線 `ClosedOct_P1` $\in \mathcal{W}_1$（起終點精確閉合 $v_8 = v_0 = (0,0)$）。其 8 條邊的外單位法向量皆為 3–4–5 畢氏單位向量，且每一條邊到對稱中心 $c = (\frac{1}{20}, \frac{3}{20})$ 的精確有向距離**恆等於 $\frac{3}{20}$**！

因此凸包 $\mathrm{conv}(\gamma_{\mathrm{oct}})$ 為精確切圓八邊形，嚴格包含圓盤 $B\bigl(c, \frac{3}{20}\bigr)$。對**任意**剛體運動 $g\in SE(2)$ 與任意方向 $u_k$：

$$
\mathrm{width}_{u_k}\bigl(g(\gamma_{\mathrm{oct}})\bigr) \ge 2 r_{\mathrm{in}} = \frac{3}{10}.
$$

而對中心對稱截面 $K_h$，$\mathrm{width}_{u_k}(K_h) = 2 s_h(u_k)$。故 $g(\gamma_{\mathrm{oct}}) \subseteq K_h$ 必然要求 $s_h(u_k) \ge \frac{3}{20}$ 對全部 $k$ 成立，立即無條件證得：

$$
h_* \ge h_{\min}(\gamma_{\mathrm{oct}}) \ge h_{\mathrm{lb}} = \max_k \frac{\max(0, \frac{3}{20} - s_0(u_k))}{s_1(u_k) - s_0(u_k)} > 0.
$$

- 在 `pythagorean_5_12_13_narrow` 中：$h_{\mathrm{lb}} = \frac{1}{15} \approx 0.06667$，$|K_{1/15}| = \frac{1443}{6250} = 0.23088$，且實際精確放置認證 $h_{\mathrm{cert}}(\text{ClosedOct\_P1}) = \frac{1}{15} = h_{\mathrm{lb}}$（**精確取等**）。
- 在 `pythagorean_5_12_13_balanced` 中：$h_{\mathrm{lb}} = \frac{1}{36} \approx 0.02778$，$|K_{1/36}| = \frac{233519}{972000} \approx 0.24025$，同樣於 `ClosedOct_P1` 上精確取等。

### 2.3 10 曲線統一代表族的精確 LP 最佳放置與 KT-R01 協同實測結果

在固定 Cayley 旋轉 $t$ 下，求最小深度 $h\in[0,1]$ 與平移 $T=(t_x,t_y)\in\mathbb{R}^2$ 使 $R_t\gamma + T \subseteq K_h$ 等價於 3 變數、9 條線性不等式之精確有理線性規劃（以 $3\times 3$ Cramer 法則精確求解）；獨立檢驗器無須信任 LP 搜尋，僅需對證書中的 $(t, t_x, t_y, h)$ 直接驗證全部 8 道精確半平面不等式 $u_k \cdot v \le s_h(u_k)$。

三組參考實測設定之精確驗證結果如下：

| 實例 ID | 截面族 | 無條件下界 $h_{\mathrm{lb}}$ | 有限 10 曲線臨界深度 $h_{\mathrm{cert}}(\Gamma)$（瓶頸曲線） | 臨界截面精確面積 $\|K_{h_{\mathrm{cert}}}\|$ | 對錨八邊形比 $\|K_{h_{\mathrm{cert}}}\|/\|K_1\|$ | KT-R01 橋接內切聯集 $\|U\|$ | KT-R01 橋接 CS 下界 $S^2/Q$ | 粗網格 $\rho$ 佔用數 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `narrow_delta_1_16` | `narrow` | `1/15` ($\approx 0.0667$) | `13/56` ($\approx 0.2321$, `V_t2`) | `811739/2352000` ($\approx 0.3451$) | `811739/2038400` ($\approx 39.82\%$) | $\approx 0.3386$（精確有理） | $\approx 0.2481$（精確有理） | 37 |
| `narrow_delta_1_32` | `narrow` | `1/15` ($\approx 0.0667$) | `13/56` ($\approx 0.2321$, `V_t2`) | `811739/2352000` ($\approx 0.3451$) | `811739/2038400` ($\approx 39.82\%$) | $\approx 0.2029$（精確有理） | $\approx 0.1605$（精確有理） | 32 |
| `balanced_delta_1_16` | `balanced` | `1/36` ($\approx 0.0278$) | `151/796` ($\approx 0.1897$, `V_t2`) | `164706911/475212000` ($\approx 0.3466$) | `164706911/411850400` ($\approx 39.99\%$) | $\approx 0.3475$（精確有理） | $\approx 0.2578$（精確有理） | 36 |

在 `narrow` 截面族中，我們以純精確有理數建立清晰且嚴格可重播的幾何階層：

$$
|K_0| = \frac{277}{1500} \approx 0.1847 \;<\; |K_{h_{\mathrm{lb}}}| = \frac{1443}{6250} = 0.2309 \;<\; |K_{h_{\mathrm{cert}}(\Gamma)}| = \frac{811739}{2352000} \approx 0.3451 \;<\; |D_0| = \frac{\pi}{4} \approx 0.7854 \;<\; |K_1| = \frac{13}{15} \approx 0.8667.
$$

其中 $|K_{h_{\mathrm{lb}}}| = 0.23088$ 幾乎緊貼現今文獻已知 Moser 凸覆蓋下界區間 $[0.2322, 0.2604]$，而 10 曲線同時覆蓋的精確 8 面體臨界截面面積 $0.34513$ 則已將錨圓面積壓縮超過 $56\%$（對 $K_1$ 壓縮超過 $60\%$）。

---

## 3. 獨立驗證與重播指令

```powershell
python .\scripts\run_agpm_moser_ads_r02.py
python .\scripts\verify_agpm_moser_ads_r02.py
python -m unittest discover -s tests -p "test_moser_agpm_ads_r02_*.py" -v
```

`moser_ads_r02_checker.py` 絕不匯入 `moser_ads_r02_core.py`、`moser_ads_r02_prover.py`、`moser_kt_r01_core.py` 或 `moser_kt_r01_prover.py`，並對任何竄改 `GUARDS`、破壞錨圓普適性 $s_1 \ge 1/2$、偽造切圓八邊形內切半徑與 $h_{\mathrm{lb}}$、違反 8 道半平面不等式、竄改臨界截面面積、或使 KT-R01 橋接放置偏離 $K_{h_{\mathrm{cert}}}$ 認證座標之證書一律拒絕。
