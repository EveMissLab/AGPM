# AGPM × Moser × Anchor-Depth R04｜非對稱 Wetzel 扇形精確有理外接族、低於 $11/42$ 臨界截面與量詞分層審計回應

- **研究代號**：`EML-AGPM-MOSER-ADS-R04`
- **直接回應審計**：`EML-AGPM-MOSER-CLOUD-AUDIT-R00`（對 commit `605299624ed787b4f91af1094e69189a135df6ab` 之雲端審計，原封收錄於 `research/AGPM_Moser_Commit_6052996_Audit_20261123/`）
- **協同模組**：`EML-AGPM-MOSER-ADS-R03`、`EML-AGPM-MOSER-ADS-R02`、`EML-AGPM-MOSER-KT-R01`
- **開發分支**：`feat/agpm-moser-kt-r01-kakeya-transfer`（純增量新增，不覆蓋 `6052996`、W0–W20、M13–M28、RH、BSD 與 `main`）
- **日期**：2026-11-23
- **正典格式**：UTF-8／LF Markdown，數學分隔符 `$...$` 與 `$$...$$`
- **獨立驗證收據 `receipt_sha256`**：`b849ba4f2ee2565a8df12320f1e0539325ba81cd00122872eaac1f430507ef54`（`source_sha256` 另獨立記於 `evidence/AGPM_MOSER_ADS_R04_LOCAL_SMOKE_SUMMARY.json` 之 `source_sha256_ledger`）

---

## 1. 對雲端審計三項建議之精確回應

`EML-AGPM-MOSER-CLOUD-AUDIT-R00` 獨立確認了 commit `6052996` 中 `Broadworm4` 寬度下界與兩組對稱八邊形截面族的全部精確有理計算，並進一步證明了**中心對稱 5–12–13 八邊形族的非最優性定理**：因 $h_* > h_{\mathrm{lb}}$ 強迫 $A(K_{h_*}) \ge 17392807/40837500 \approx 0.4259 > 11/42 > \pi/12 \ge \alpha_c$，這兩組指定對稱族不可能包含凸 Moser 全域最優解。

本輪（ADS-R04）保留所有既有收據不動，以零浮點純 `fractions.Fraction` 實作三項結構升級：

| 審計議題 | ADS-R04 解決方案與驗證狀態 |
| :--- | :--- |
| 1. 中心對稱八邊形族受限於 $\ge 0.4259 > 11/42$ | **已突破**：建構 11 面**非中心對稱**精確有理凸多邊形 $W_{\mathrm{rat}}$，純整數代數證明 $S_{30^\circ} \subsetneq W_{\mathrm{rat}}$ 且 $A(W_{\mathrm{rat}}) = \frac{293272845155447}{1119824935278840} \approx 0.26189169 < \frac{11}{42} \approx 0.26190476$；並以此為頂部 $K_1=W_{\mathrm{rat}}$ 建構兩組非對稱單調族（等比徑向縮放 `radial` 與各向異性楔邊夾緊 `pinch_anisotropic`），將 12 曲線同時放置面積壓至 $\approx 0.26173 < \frac{\pi}{12} < \frac{11}{42}$。 |
| 2. 嚴格區分三層高度量詞與雙軌上界前提 | **已強制分層**：(a) 無條件自足上界 $R_{\mathrm{univ}}$（$29/50 = 0.58$）與文獻條件式上界 $W_{\mathrm{rat}}$（$< 11/42$，條件依賴 Panraksa–Wichiramala 2021）在 JSON 與 `GUARDS` 中徹底分列；(b) 將無條件路線 A 面積排除下界 `h_lb_unconditional_area_exclusion`、離散網格可行上界 `h_cert_grid_ub_gamma_12` 與尚未證明的連續全域極小 `h_star_continuous_gamma_12_proved = False`、全空間普適 `h_star_all_W1_universality_at_h_cert_proved = False` 明確拆分。 |
| 3. `receipt_sha256` 與 `source_sha256` 區隔 | **已建立雙雜湊總帳**：`AGPM_MOSER_ADS_R04_LOCAL_SMOKE_SUMMARY.json` 同時分別記錄 `receipt_sha256`（正規 JSON 重播收據雜湊）與 `source_sha256_ledger`（KT-R01／ADS-R02／ADS-R03／ADS-R04 四份 Markdown 原稿之原始位元雜湊），並由整合測試自動核對。 |

---

## 2. 核心精確有理構造：$W_{\mathrm{rat}}$ 與非對稱單調族 $K_h$

### 2.1 純整數代數外接 Wetzel $30^\circ$ 圓扇形（$S_{30^\circ} \subsetneq W_{\mathrm{rat}}$）

取楔形半角 Cayley 參數 $t_w = \frac{131}{995}$，得精確畢氏單位向量 $(c_w, s_w) = \left(\frac{486432}{503593}, \frac{130345}{503593}\right)$（$c_w^2+s_w^2=1$）。由純有理不等式：

$$
2 - \frac{s_w}{c_w} = \frac{842519}{486432} > 0, \qquad \left(\frac{842519}{486432}\right)^2 < 3 \implies \tan\alpha_w = \frac{s_w}{c_w} > 2 - \sqrt{3} = \tan 15^\circ,
$$

故法向量 $(-s_w, \pm c_w)$、支撐值 $0$ 的兩條射線嚴格包住整個 $|\theta|\le 15^\circ$ 楔角。右側圓弧選取 9 條精確 Cayley 單位法向量（$t\in\{0, \pm\frac{1}{32}, \pm\frac{1}{16}, \pm\frac{3}{32}, \pm\frac{1}{8}\}$），支撐值皆為 $1$；由 Cauchy–Schwarz 不等式 $u_k\cdot x \le \|u_k\|_2\|x\|_2 \le 1$，這 9 道半平面無條件包住單位圓盤 $r\le 1$。

由此組成的 11 面精確有理凸多邊形 $W_{\mathrm{rat}}$ 精確滿足：

$$
S_{30^\circ} \subsetneq W_{\mathrm{rat}}, \qquad A(W_{\mathrm{rat}}) = \frac{293272845155447}{1119824935278840} \approx 0.26189169 \;<\; \frac{11}{42} \approx 0.26190476.
$$

依 Panraksa–Wichiramala（2021）證明 $S_{30^\circ}$ 為全體單位曲線 $\mathcal{W}_1$ 之普適凸覆蓋，$W_{\mathrm{rat}}$ 在該文獻前提下亦為普適凸覆蓋（`unconditional_self_contained_proof_of_wetzel_sector_proved` 誠實保持 `False`）。

### 2.2 兩組非對稱單調族 $K_h$、三層量詞與 KT-R01 橋接實測

兩組單調嵌套族皆以 $K_1 = W_{\mathrm{rat}}$ 為頂部，且底部面積嚴格低於路線 A 全 $SE(2)$ 強迫下界 $\frac{219}{1000} = 0.219$（由 `Broadworm4` + `UnitSeg` 攜帶證明）：
- **`wetzel_wedge_11_radial`**：$s_0 = (0, \frac{9}{10}, \dots, \frac{9}{10}, 0)$，$A(K_0)\approx 0.212132 < 0.219$。
- **`wetzel_wedge_11_pinch_anisotropic`**：$s_0 = (-\frac{1}{25}, 1, \dots, 1, -\frac{1}{25})$（外弧固定於單位圓切線、僅對楔形兩腰各向異性向內夾緊），$A(K_0)\approx 0.187877 < 0.219$。

三組參考設定經零浮點產生器（純整數定點預篩＋精確 `Fraction` $3\times 3$ Cramer LP）與嚴格隔離之獨立檢驗器認證結果如下：

| 實例 ID | 截面族 | 第一層：無條件面積排除 $h_{\mathrm{lb}}$（$\|K_{h_{\mathrm{lb}}}\| < 0.219$） | 第二層：12 曲線網格可行上界 $h_{\mathrm{cert,grid}}$（瓶頸） | 臨界截面精確面積 $\|K_{h_{\mathrm{cert,grid}}}\|$（是否 $< 11/42$） | KT-R01 橋接聯集 $\|U\|$ | KT-R01 橋接 CS 下界 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `wetzel_radial_delta_1_16` | `radial` | `7/50` ($0.1400$, $\|K\| \approx 0.21878$) | `6381/6401` ($\approx 0.996875$, `UnitSeg`) | $\approx 0.261728$（**`True`，且 $< \pi/12$**） | $\approx 0.3282$ | $\approx 0.2601$ |
| `wetzel_radial_delta_1_32` | `radial` | `7/50` ($0.1400$, $\|K\| \approx 0.21878$) | `6381/6401` ($\approx 0.996875$, `UnitSeg`) | $\approx 0.261728$（**`True`，且 $< \pi/12$**） | $\approx 0.2124$ | $\approx 0.1665$ |
| `wetzel_pinch_anisotropic_delta_1_16` | `pinch_anisotropic` | `11/25` ($0.4400$, $\|K\| \approx 0.21897$) | `3216981543/3223498793` ($\approx 0.997978$, `UnitSeg`) | $\approx 0.261730$（**`True`，且 $< \pi/12$**） | $\approx 0.3252$ | $\approx 0.2541$ |

特別值得注意：在先前對稱八邊形族中把面積頂到 $0.4259$ 的 `Broadworm4`，在此非對稱楔形族 `radial` 內僅需 $h \approx 0.0507$（面積 $\approx 0.2143$）即完全容納，驗證了審計指出的「非對稱自由度是進入 $[0.219, 0.2619]$ 戰區之必要條件」。

---

## 3. 誠實保留之開放義務（`GUARDS` 強制為 `False`）

- `unconditional_self_contained_proof_of_wetzel_sector_proved`: `False`（$W_{\mathrm{rat}}$ 普適性依賴 Panraksa–Wichiramala 2021；完全自足無條件上界仍為 $R_{\mathrm{univ}} = 29/50$）
- `h_star_continuous_gamma_12_proved`: `False`（$h_{\mathrm{cert,grid}}$ 僅為離散 Cayley 旋轉網格上之可行上界）
- `h_star_all_W1_universality_at_h_cert_proved`: `False`
- `exact_moser_convex_constant_alpha_c_solved`: `False`
- `equality_shape_rigidity_unique_moser_cover_proved`: `False`
- `nonconvex_moser_global_optimum_proved`: `False`
- `lean_coq_checked`: `False`

---

## 4. 獨立驗證與重播指令

```powershell
python .\scripts\run_agpm_moser_ads_r04.py
python .\scripts\verify_agpm_moser_ads_r04.py
python -m unittest discover -s tests -p "test_moser_agpm_ads_r04_*.py" -v
```
