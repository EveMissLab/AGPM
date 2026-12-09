# AGPM × Moser × Kakeya（SNAIL-R01）｜「單折後捲曲」蝸牛形容器假說之公平實驗、全 $SE(2)$ 精確有理 `UNSAT` 證明與非對稱扇形比較

- **研究代號**：`EML-AGPM-MOSER-SNAIL-R01`
- **任務來源**：`EML-AGPM-MOSER-SNAIL-R00`（原封收錄於 `research/AGPM_Moser_Snail_Handoff_R00_20261123/`，通過 `src/verify_release.py` 21/21 項目與 `tests/test_snail_probe.py` 17/17 測試）
- **協同模組**：`EML-AGPM-MOSER-ADS-R04`、`ADS-R03`、`ADS-R02`、`KT-R01`
- **開發分支**：`feat/agpm-moser-kt-r01-kakeya-transfer`（純增量新增，不覆蓋 W0–W20、M13–M28、RH、BSD 與 `main`）
- **日期**：2026-11-23
- **正典格式**：UTF-8／LF Markdown，數學分隔符 `$...$` 與 `$$...$$`
- **獨立驗證收據 `receipt_sha256`**：`e4b6e62cc3670261ede7b855c550e120fa65277caceed80cfda417ddf1753084`

---

## 1. 核心科學裁決（對蝸牛假說的精確雙重答案）

本輪嚴格依照交接書 E0–E4 規格，在**不預設假說正確、優先尋找反例**的前提下完成實驗與精確有理證明，給出一個既誠實又具啟發性的雙重結論：

1. **在固定預算（$B=2.4$）的 0／1／2 折螺旋走廊家族內部，「單折後捲曲」確實勝出（數值觀測 `NUMERICAL_CANDIDATE`）**：
   - 修正 R00 初版粗格（$12\times 6\times 6$、僅測 $\rho=0.06$）後，以 15 條精確有理單位長曲線（12 條 AGPM 曲線＋3 條新建對抗曲線 `ClosedTri345_P1`、`CombZigZag_8`、`DoubleHook_S`）掃描臨界厚度 $\rho_{15}^*$：
     - `single_fold_coil`（1 折）：$\rho_{15}^* \in (0.0950, 0.0956]$，$A_{\mathrm{union}} = 0.42975$，$A_{\mathrm{conv}} = 0.62110$（**三者最佳**）
     - `two_fold_coil`（2 折）：$\rho_{15}^* \in (0.1225, 0.1231]$，$A_{\mathrm{union}} = 0.49336$，$A_{\mathrm{conv}} = 0.63798$（雙髮夾過度夾扁內部空間，反而迫使寬 V 與寬蟲需要更大 $\rho$）
     - `direct_coil`（0 折）：$\rho_{15}^* \in (0.1281, 0.1288]$，$A_{\mathrm{union}} = 0.65858$，$A_{\mathrm{conv}} = 0.86360$
   - 進一步開放單折參數搜尋後，最佳單折蝸牛可壓到 $A_{\mathrm{union}} = 0.35903$（$A_{\mathrm{conv}} = 0.51706$，$B=2.2, r_f=0.08, \ell_f=0.25, r_0=0.30, b=0.02, \rho=0.085$），優於非圓形矩形 $R_{\mathrm{univ}}$（$0.58$）與錨圓盤 $D_{1/2}$（$\pi/4\approx 0.7854$）。

2. **但在全域平面容器比較中，「等寬螺旋走廊」假說被非對稱楔形 $W_{\mathrm{rat}}$ 明確反駁**：
   - ADS-R04 所建構之 11 面非對稱 Wetzel 扇形精確有理外接多邊形 $W_{\mathrm{rat}}$，在純精確有理數下**同時容納全部 15/15 條測試曲線**（含 3 條新建對抗曲線），其精確面積為 $A(K_{6381/6401}) \approx \mathbf{0.261728} < \frac{\pi}{12} < \frac{11}{42}$。
   - 無論比非凸真聯集面積 $A_{\mathrm{union}}$（$0.2617$ vs. 最佳化單折 $0.3590$，再省 **27.1%**）或凸包面積 $A_{\mathrm{conv}}$（$0.2617$ vs. $0.5171$，再省 **49.4%**），非對稱收斂楔形均全面勝出。
   - **幾何根因**：等寬走廊的單位伸展臂從頭到尾都花費 $2\rho$ 寬度的面積，且為容納閉曲線與寬 V 必須把相鄰旋圈膨脹到互相黏合；將走廊改為向尖端漸縮的非對稱楔形，能同時消除兩端冗餘面積。

3. **E4 精確有理全 $SE(2)$ `UNSAT` 證明（徹底升級 R00 的 `NOT_FOUND_IN_SAMPLE`）**：
   - 對 R00 原始三組 $(B=2.4, \rho=0.06)$ 螺旋容器，各建構保守的 $1/100$ 有理方格覆蓋 $K \subseteq K_{\mathrm{outer}}$，並以純 `Fraction`（獨立檢驗器零 `float`、零 `shapely`、零三角函數、零 $\pi$）窮舉覆蓋全部連續 $SE(2)$ 空間，無條件證得**不存在任何剛體運動 $g\in SE(2)$ 能將閉合周長 1 畢氏八邊形 `ClosedOct_P1` 置入 $K_{\mathrm{outer}}$（從而絕不可能置入 $K$）**！

---

## 2. E4 全 $SE(2)$ 精確有理四元樹 `UNSAT` 證明機制

利用 `ClosedOct_P1` 的兩項純精確有理幾何性質：
1. **精確 4 重旋轉對稱與外接半徑**：以中心 $c = (\frac{1}{20}, \frac{3}{20})$ 平移後，$(-y, x)$ 恆屬於頂點集，故 Cayley 參數 $t \in [0, 1]$（對應 $\theta = 2\arctan t \in [0, \pi/2]$）即完整覆蓋全部 $SO(2)$；最大半徑平方 $R^2 = \frac{9}{320} < \left(\frac{17}{100}\right)^2 = R_{\mathrm{ub}}^2$。
2. **精確內切圓半徑 $r_{\mathrm{in}} = \frac{3}{20}$**：任何包含 `ClosedOct_P1` 之容器外框 $[x_{\min}, x_{\max}]\times[y_{\min}, y_{\max}]$ 內，其中心 $(t_x, t_y)$ 必落於 $[x_{\min}+\frac{3}{20}, x_{\max}-\frac{3}{20}]\times[y_{\min}+\frac{3}{20}, y_{\max}-\frac{3}{20}]$。

將 $t\in[0,1]$ 切為 $N_t = 16$ 段 $[t_a, t_b]$，因 $\frac{d}{dt}(2\arctan t) = \frac{2}{1+t^2}$，以中點 $t_m = \frac{t_a+t_b}{2}$ 近似該段旋轉的最大角度誤差嚴格滿足純有理界

$$
\Delta_\theta \;\le\; \frac{t_b - t_a}{1 + t_a^2}.
$$

對每段旋轉，在中心平移矩形上做完全不重疊的二進四元樹（dyadic quadtree）分割，每個葉節點 $(d, q_x, q_y)$ 具半寬 $(\Delta_x, \Delta_y)$，其內任意姿態下任一頂點相對葉中心之位移至多 $\Delta_{\max} = R_{\mathrm{ub}}\Delta_\theta + \Delta_x + \Delta_y$。只要該葉的見證頂點 $v_{\mathrm{wit}}$ 滿足精確有理距離不等式

$$
\operatorname{dist}^2\bigl(v_{\mathrm{wit}}, K_{\mathrm{outer}}\bigr) \;>\; \Delta_{\max}^2,
$$

且同段所有葉節點兩兩無祖先重疊並滿足 $\sum 4^{-d} = 1$，即構成**零缺口之全 $SE(2)$ 精確有理 `UNSAT` 證書**：

| R00 螺旋容器（$B=2.4, \rho=0.06$） | Shapely $A_{\mathrm{union}}$ | 保守 $1/100$ 外覆網格數（面積） | 精確有理排除四元樹葉總數（16 角度段） | 獨立純標準庫檢驗狀態 |
| :--- | :---: | :---: | :---: | :--- |
| `direct_coil`（0 折） | `0.299300` | `3,403`（`3403/10000`） | `1,531` | **`ALL_SE2_UNSAT`（PASS）** |
| `single_fold_coil`（1 折） | `0.281472` | `3,172`（`793/2500`） | `1,756` | **`ALL_SE2_UNSAT`（PASS）** |
| `two_fold_coil`（2 折） | `0.249877` | `2,838`（`1419/5000`） | `1,228` | **`ALL_SE2_UNSAT`（PASS）** |

---

## 3. 誠實證據等級與保留開放義務

- `RIGOROUS_ALL_SE2_UNSAT`：三組 R00 螺旋在 $(B=2.4, \rho=0.06)$ 對 `ClosedOct_P1` 嚴格無解（4,515 片四元樹葉獨立重驗通過）。
- `FINITE_SUITE_WITNESS`：15 條精確有理單位曲線（含 3 條新建對抗曲線 `ClosedTri345_P1`、`CombZigZag_8`、`DoubleHook_S`）同時置入 $W_{\mathrm{rat}}$（$h_{\mathrm{cert,grid}} = 6381/6401$，面積 $\approx 0.261728 < 11/42$）。
- `NUMERICAL_CANDIDATE`：固定預算 $B=2.4$ 厚度掃描與單折參數最佳化比較表。
- **全部保持 `False`（OPEN）**：`single_fold_snail_globally_optimal_proved`、`snail_universality_over_all_W1_proved`、`unconditional_self_contained_W_rat_universality_proved`、`nonconvex_moser_global_optimum_proved`、`convex_moser_global_optimum_proved`、`unique_moser_shape_proved`、`lean_coq_checked`。

---

## 4. 獨立驗證與交付指令

```powershell
python .\scripts\run_agpm_moser_snail_r01.py
python .\scripts\verify_agpm_moser_snail_r01.py
python .\scripts\build_snail_r01_deliverable_zip.py
python -m unittest discover -s tests -p "test_moser_agpm_snail_r01_*.py" -v
```
