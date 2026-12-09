# AGPM × Moser｜Commit 6052996 雲端整合核對與截面族非最優性精確證書

- 文件代號：`EML-AGPM-MOSER-CLOUD-AUDIT-R00`
- 日期：2026-11-23
- 審查形式：基於 GitHub connector 讀取的三份 formal source、commit metadata、replay/smoke 收據、程式與測試，以及單獨撰寫的 Python `Fraction` 審計程式。
- 審查範圍：**讀取、核對及獨立有限代數重算**；未寫入 GitHub，未聲稱完整重播三套原有測試或 Lean 形式化。
- 正典：本 UTF-8 LF Markdown；數學原稿僅使用 `$...$` 及 `$$...$$`。

## 1. GitHub 實際整合狀態

來源：[commit 6052996](https://github.com/kakon77777-commits/AGPM/commit/605299624ed787b4f91af1094e69189a135df6ab)。

- 分支 `feat/agpm-moser-kt-r01-kakeya-transfer` 的 HEAD 確為 `605299624ed787b4f91af1094e69189a135df6ab`。
- 相對 `74c52575f3fc0ab5ab9f5d0ee52042bda7fcd5a2`，恰好前進一個 commit，78 個檔案全部是新增，既有檔案無變更、無刪除。
- 讀取時 `main` HEAD 為 `a284263b7cb3a7d9d8acbc3333d168f1279030d2`；本次未對任何分支執行寫入操作。
- 已存在三組 `core`、`prover`、`checker`、腳本及單元／整合測試；各組 `GUARDS` 明確保留未完成證明義務。
- Commit message 報告 KT-R01 `24/24`、ADS-R02 `22/22`、ADS-R03 `21/21` 及 W20 `77/77` 通過；本獨立審計**未在 GitHub 以外完整執行原專案全部測試**。所查的 combined commit statuses 回傳空陣列，不等價於宣稱工作流程執行成功或失敗。

## 2. 三線主要成果與必要界線

### KT-R01

- 輸出精確單位長 Cayley 折線；使用相異曲線覆蓋數，避免同一曲線的多方格重複計數。
- 對固定放置的有限曲線族，驗收聯集面積、重疊二次矩及 Cauchy–Schwarz（CS）下界；提供去叢加權 CS 與端點距離譜的全 $SE(2)$ 分離判準。
- **OPEN**：所有獨立剛體放置上的尺度一致非聚集不等式；故不能由目前有限重疊算例直接聲稱新的 Moser 普適面積界。

來源：[KT-R01 formal source](https://github.com/kakon77777-commits/AGPM/blob/605299624ed787b4f91af1094e69189a135df6ab/docs/agpm/AGPM_MOSER_KT_R01_FORMAL_SOURCE_2026-11-23.md)。

### ADS-R02

- 兩個單調嵌套的 5–12–13 支撐法向八邊形族；頂部包含半徑 $1/2$ 的普適圓盤。
- 經緊緻性，完整曲線族的共同可行高度存在；以閉合八邊形提供正的高度必要下界。
- 十條曲線取得共用截面及精確有理放置。所謂 `h_cert(Γ)` 是**已證可行的上界**；只有在全部連續旋轉與平移上證明全域最佳，才能當成真正的 $h_*(\Gamma)$。
- **OPEN**：有限代表族充分性、該截面對全部曲線的普適性、截面族對全域極值的逼近完備性。

來源：[ADS-R02 formal source](https://github.com/kakon77777-commits/AGPM/blob/605299624ed787b4f91af1094e69189a135df6ab/docs/agpm/AGPM_MOSER_ADS_R02_FORMAL_SOURCE_2026-11-23.md)。

### ADS-R03

- 建立有限強迫族的全剛體放置面積界，文稿主張 $\alpha_c>219/1000$，並經尺度縮放導出逃逸長度不等式。
- 構造無條件普適的 $1\times 29/50$ 非圓形矩形，面積 $29/50$，比半徑 $1/2$ 圓盤小，但**不是新的最佳數值紀錄**。
- 十二條曲線同時放置的 `h_cert` 只給有限測試族可行截面，不等於全體曲線普適，更不等於 Moser 最優解。
- **OPEN**：精確 $\alpha_c$、匹配上下界、所有等號形狀唯一性、非凸版本最優、Lean／Coq。

來源：[ADS-R03 formal source](https://github.com/kakon77777-commits/AGPM/blob/605299624ed787b4f91af1094e69189a135df6ab/docs/agpm/AGPM_MOSER_ADS_R03_FORMAL_SOURCE_2026-11-23.md)。

## 3. 新增精確審計定理：ADS-R03 兩個指定截面族均非全域最優候選

**定理（在文稿定義的兩個 $K_h$ 族及既有普適扇形定理下）。** `r_univ_5_12_13_narrow` 與 `r_univ_5_12_13_sleek` 兩族中的任何全曲線普適截面，其面積都嚴格大於已知凸普適容器的面積，因此這兩個**指定族**不包含凸 Moser 全域面積最小解。

**證明。** 取四段長度為 $11/50,7/25,7/25,11/50$，三個 Cayley 轉角為 $1/8,22/15,1/8$ 的 `Broadworm4`。直接從各段精確有理向量重建其五頂點，求凸包各邊法向的最小寬度平方，得到

$$
w_{\min}(\mathrm{Broadworm4})^2
=\frac{1075925150484804}{5608231266015625}
>\left(\frac{219}{500}\right)^2.
$$

因此，任何包含某個剛體放置的 `Broadworm4` 的 $K_h$，其垂直方向寬度必大於 $219/500$。文稿的兩個截面族是中心對稱凸八邊形，其垂直寬度為兩倍垂直支撐量，故要求 $s_h((0,1))>219/1000$。

依 ADS-R03 的精確有理支撐規格：

- `narrow`：$s_0((0,1))=1/8$，$s_1((0,1))=29/100$，所以 $h>94/165$。
- `sleek`：$s_0((0,1))=1/10$，$s_1((0,1))=29/100$，所以 $h>119/190$。

因 $K_h$ 隨 $h$ 單調嵌套，且面積單調，從八個相鄰法向支撐直線的精確交點與鞋帶公式，獨立得到

$$
A(K^{\mathrm{narrow}}_{94/165})
=\frac{17392807}{40837500}
\approx0.4259028344,
$$

$$
A(K^{\mathrm{sleek}}_{119/190})
=\frac{46825439}{108300000}
\approx0.4323678578.
$$

另一方面，Panraksa–Wichiramala（2021）證明半徑 $1$、開角 $30^\circ$ 的凸圓扇形容納所有單位長平面曲線，其面積為 $\pi/12$。這個扇形有反射對稱軸，故即使原文允許反射，也能將反射配置轉成保向剛體運動的配置。由阿基米德有理不等式 $\pi<22/7$，得 $\pi/12<11/42$。

獨立整數算術證明：

$$
\frac{17392807}{40837500}>\frac{11}{42}>\frac\pi{12},
\qquad
\frac{46825439}{108300000}>\frac{11}{42}>\frac\pi{12}.
$$

故兩個截面族的任何全曲線普適截面，面積皆大於一個已知普適凸容器；它們不能達到全域最小面積。證畢。

**判讀：** 本定理不是反駁 ADS-R03 的有限強迫不等式，也不是一般 Moser 問題的解。它精確指出：目前這兩個刻意選定的深度插值族，只能當實驗性配置族，而不是最優容器形狀的完備參數化。新候選族應允許各向異性、邊法向變化、支撐結構變化，且至少容納已知扇形與更小面積的普適凸構造。

外部來源：Panraksa, C. & Wichiramala, W., *Wetzel's sector covers unit arcs*, Periodica Mathematica Hungarica 82 (2021), 213–222, DOI: [10.1007/s10998-020-00354-x](https://doi.org/10.1007/s10998-020-00354-x)。

## 4. SHA-256 原稿與驗證收據是兩種不同標的

三個使用者列出的 SHA-256：

- KT-R01：`be94494d67695e82a3c5ec2f4376bdc2d7ba268106d8bb3f9d22d3e1682a67e1`
- ADS-R02：`3d8e4589a68e798ecb696e45414a93fb08d2659cc6bae84c090924adcd224fdf`
- ADS-R03：`7fc7069add0a2e5b6b9f53a99539e645e48a84cfe97dcc15519b12a3bb7d39f7`

在程式 `scripts/run_agpm_moser_*.py` 中，它們來自 `digest(receipt)`，即規範化 JSON `REFERENCE_REPLAY.json` 的 SHA-256，而**非** `docs/agpm/*FORMAL_SOURCE*.md` 檔案的 SHA-256；`LOCAL_SMOKE_SUMMARY.json` 將之另記為 `receipt_sha256`，這個設計本身正確。若正式索引要標註 Markdown 原稿雜湊，應使用另一個欄位。

從 GitHub `fetch_file` 返回的原稿 UTF-8 字元內容獨立運算所得原稿 SHA-256（請在本地端用 raw bytes 再核對一次）為：

| 原稿 | Markdown 內容 SHA-256 |
|---|---|
| KT-R01 | `e1dc7fa644033992bcf2cddf0cdb9fe0de354d39fad77822357cb74642418d7e` |
| ADS-R02 | `0f7846ce27f19675cee83eb9eeb2d4011fb79ff764d009e8bdc08d1713276bb2` |
| ADS-R03 | `71a9edd46bc7810da9683efeacd76361f4a4840f64d8f8061d363e9a57a12146` |

## 5. 獨立驗收邊界及下一步

本包 `verify_independent.py` 不依賴 AGPM 專案：重建 Broadworm4 的單位長度、各邊精確有理頂點、凸包最小寬度平方、兩族八邊形的完整支撐交點、精確面積、頂部 $29/50$、底部面積、與已知扇形的嚴格有理比較。這不是完整自動重播三套 AGPM 模組，也不是 Lean 檢查器。

建議下一輪先做三件事：

1. 保留既有分支和全部原收據不動；在新 audit 分支／本地工作樹將 `receipt_sha256` 與 `source_sha256` 分別命名。
2. 改進 `K_h` 搜尋空間，使它不局限在現有八個固定法向量與固定支撐插值；將已知普適扇形納入候選，避免一開始便把真最優排除在外。
3. 將真正的 `h_*(\Gamma)=\inf_{\theta,t} h`、全曲線普適性和最優唯一性分別列作不可互換的待證命題；有限示例通過只提供上界及可行性。

**結論：** 這個 GitHub commit 是可讀、可追溯的研究工程整合；三套證書的局部功能與保留的 OPEN 邊界有明確紀錄。審計另外發現了可精確證明的**模型族非最優性**，它要求更換候選截面族，並不需要撤回既有的有限有理證書。
