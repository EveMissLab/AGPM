# AGPM Moser's Worm 2026 — 敵意獨立審稿報告（Hostile Independent Referee）

- 審稿日期：2026-12-10（本機執行，Windows 10，Python 3 / Lean 4.36.0）
- 審稿對象：本 repo 的 `moser-record/`（來源為私有研究 repo 提交 `e9c5678`，審稿時全程唯讀），以及作者預先建好的兩棵 Lean 樹（HYB50 281 模組、K4-09992x 158 模組）。
- 原則：不採信任何宣稱或摘要；所有數字都由本機實跑取得。另寫兩支**與受審驗證器不共用程式碼**的獨立檢查器（[`scripts/ub_independent.py`](scripts/ub_independent.py)、[`scripts/op67_independent.py`](scripts/op67_independent.py)），以及一支嚴格不等式補強（[`scripts/op67_strict_exact.py`](scripts/op67_strict_exact.py)）。
- 原始輸出：本機 log（未公開；摘要見下表）。

---

## 1. 已實際執行的命令與輸出摘要

| # | Tier | 命令（摘要） | 輸出摘要 | 判定 |
|---|---|---|---|---|
| 1 | 0 | 逐行閱讀 `verify_ub_certificate.py`(321)、`Core.lean`(368)、`Geometry.lean`(26)、`MoserOpenProblem67.lean`(269)、`verify_H685_pure_rational.py`(89)、`moser_ub_lean_full.py` | 證明檢查路徑中無 float；無 `sorry`/`axiom`/`native_decide`/自訂 tactic；無跳過葉子。所有 shard 證明皆 `by unfold leafProp_k; decide`。發現見 §2 | PASS（附發現） |
| 2 | 0 | 預建 0245690 樹結構檢查（grep/腳本） | 526 個 `matProp_k` 綁定 [g₂ₖ, g₂ₖ₊₁]；escTable 1052 鍵 = g 索引；31,480 個 leafProp 各綁自身 key 並以 `decide` 證；263 shard 全數納入 `allShardsOK` | PASS |
| 3 | 0 | `tests/test_moser_world_record_smoke.py` | 4/4 PASS，18.4 s | PASS |
| 4 | 0 | `sha256sum` 兩個 `.json.gz` | HYB50 = `4e388c482e1f…`、K4 = `f8a6f6fb5553…`，與宣稱一致 | PASS |
| 5 | 1 | `python -I -B verify_H685_pure_rational.py` | `PASS: Exact Pythagorean worm Z* (length=1), H_{6.85 deg} subset T_Q …`，0.2 s | PASS |
| 6 | 1 | `lean MoserOpenProblem67.lean` + `#print axioms` | 編譯通過 2.8 s；公理僅 [propext, Classical.choice, Quot.sound]，部分定理不依賴任何公理 | PASS |
| 7 | 1 | `python -I op67_independent.py MoserOpenProblem67.lean`（我的獨立檢查器） | (1) W_i = κλ_i n_i 同一 κ>0，Lean `Htot` ≥ 精確值（保守方向）；(2) Lean 頂點 = Z*×3900 置中；(3–4) 44 葉以**精確 H** 在其**實數** t 區間上為正，四個 (μ,σ) 類各覆蓋 t∈[−1,1]；(5) 浮點掃 4×10⁵ 個 θ，最小餘量 1.217×10⁻⁴ > 0；(6) T_Q ⊇ H_t 直到 t ≈ 6.851906° | PASS |
| 8 | 1 | `python -I op67_strict_exact.py`（純有理數） | T_Q ⊇ H_t：6.85 ✔、6.851 ✔、6.8515 ✔、**6.8518 ✔**、6.8519 ✘ | PASS（嚴格不等式成立） |
| 9 | 2 | `python -I -B verify_ub_certificate.py`（選項 A，sub-0.246） | 11,164 葉 / 22,327 節點，min B = 1.00000003 ≥ 1，diam² = 1.02997848 > 1，455 s | PASS |
| 10 | 2 | 同上（選項 B，冠軍 HYB50） | 31,480 葉 / 62,959 節點，min B = 1.00000010 ≥ 1，diam² = 1.03233309 > 1，862 s | PASS |
| 11 | 2 | `python -I ub_independent.py <0245938.json.gz>`（獨立檢查器，**每一葉**全檢） | 面積 = 0.245938263274（= 證書）；Lemma 4.4 前提成立；分割自 [0,45]² 精確互斥且完備；11,164 葉全部通過；min B = 1.0000000286；8 m 40 s | PASS |
| 12 | 2 | 同上（0245690） | 面積 = 0.245689995361（= 證書）；31,480 葉全部通過；min B = 1.0000000963；30 m 53 s | PASS |
| 13 | 3 | 預建樹 `lean Main.lean`（0245938 / 0245690） | 158 / 281 oleans，exit 0，2 m 32 s / 6 m 01 s；`world_record_certificate_verified` 公理 = [propext, Classical.choice, Quot.sound] | PASS |
| 14 | 3 | 零信任重建：`python -u -I -B moser_ub_lean_full.py <cert> <新目錄> …`（兩張證書） | 從 `.json.gz` 重新生成並編譯：0245938 140 shard + 14 MatShard + Main，`ALL_PASS=True`，28 m 35 s；0245690 263 shard + 14 MatShard + Main，`ALL_PASS=True`，74 m 30 s；公理同上 | PASS |
| 15 | 3 | `cmp` 重建樹 vs 預建樹 | 0245938：158/158 檔逐位元相同；0245690：281/281 檔逐位元相同 | PASS |


---

## 2. 程式碼與數學邏輯審查發現

### 2.1 上界證書（Keller §4 歸約）

**Tier 4 前提對照**（Keller, arXiv:2609.21968, §4.1–4.4）——下列每項皆由受審 Python 驗證器**與**我的獨立檢查器各自確認：

| Keller 前提 | 本證書狀態 |
|---|---|
| Lemma 4.2：K 有界閉、含單位線段 | 四邊形，diam² = 1.0323 / 1.0300 > 1 ✔ |
| Lemma 4.3：Q 的正規形 | 與 K 無關 ✔ |
| Lemma 4.4：h₀ = h₁ = 0、n₀,n₁ 獨立、a_j0,a_j1 > 0、h_j > 0、四邊描述 | ✔（含 a₀n₀ + a₁n₁ + n_j = 0 精確恆等式） |
| 接觸方向：單位、P± = (0,−1)、R 在開右半平面、L 在開左半平面、嚴格 CCW | ✔（Lean 未檢半平面，見 F4） |
| 支撐關係與底邊乘子 (−1,−1) | ✔ |
| 族 F(R) 四階段 | 與 Keller 表逐項一致 ✔ |
| 葉條件 B ≥ 1、Σf = 0、前綴範數 ≤ 1 | 全葉 ✔ |
| 矩形 (p,q) 完備覆蓋 [0,kR]×[0,kL] | 精確集合分割 ✔ |

**發現**

- **F1（中，工具層）** `verify_ub_certificate.py` 所有檢查都用 `assert`。以 `python -O` 執行時檢查全數消失，仍會印出 PASS。我未用 `-O`。建議改為顯式 `if …: raise`。
- **F2（低，元資料）** 驗證器印出的 `SHA256 (gzip)` 其實是**解壓後 JSON** 的雜湊（`68f8f60a…` / `a9af4b78…`），不是 `.json.gz` 檔的雜湊（`4e388c48…` / `f8a6f6fb…`）。AGPM 網站 `cases.json` 的 `gzip_sha256` 沿用了這個錯誤標籤（網站已於 2026-12-10 修正，改為兩個分開命名的雜湊）。不影響正確性，但會誤導外部重現者。
- **F3（低，可重現性）** 接觸方向**未存於證書**，由驗證器以浮點 `math.tan` + `limit_denominator(500)` 重新生成，之後才做精確檢查。正確性不受影響（Keller 的方向是自由參數，只需滿足條件，而條件是精確檢查的），且我確認重新生成的列表與 Lean `Geometry.lean` 中的明確整數列表**完全一致**。但跨平台重現依賴浮點行為；建議把方向寫入證書。
- **F4（低，形式化缺口）** Lean `checkContactDirs` 檢查長度、單位性、P±、中點方向與嚴格 CCW，但**未檢查** R 在開右半平面、L 在開左半平面。資料本身滿足（我的檢查器確認）。建議補進 Lean。
- **F5（結構性，決定裁決層級）** Lean 定理 `world_record_certificate_verified` 證的是「這份有限資料通過全部布林檢查」加上多邊形精確面積比較。**從「有限證書通過」到「每條單位長度蟲都能放進 Q」的連續歸約（Keller Lemma 4.2–4.4）未被形式化**，是引用 Keller 預印本。Keller 本人的 Lean 形式化針對他自己的 K；§4 並未對一般 K 陳述定理，但依文本，其引理只用到上表所列條件。這是 CONDITIONAL 的來源。
- 數值餘量：min B = 1.0000000963（冠軍）/ 1.0000000286（sub-0.246），非常薄，但全程精確有理數運算，薄不構成問題。

### 2.2 Open Problem 6.7（Panraksa & Wichiramala, arXiv:2611.16204）

- 蟲 Z*：11/60 + 19/30 + 11/60 = 1，轉角 (16/65)² + (63/65)² = 1，精確 ✔。
- T_Q ⊇ H_6.85°：
  - Pell 界 1351² = 1,825,201 > 3·780² = 1,825,200，所以 n₁ 的角度 > 120°；
  - π 夾在 (3.14159265, 3.14159266)；
  - arctan 用交錯 Taylor 上下界，cos x ≤ 1 − x²/2 + x⁴/24 對所有 x 成立；
  - 方向推論（cos 在 [0,π] 遞減）正確 ✔。
  - 幾何上，H_t 對 n₂ 的最大支撐值只在 t 處的弧端點與 30° 頂點取到，兩個條件 c1_ub < h₂、c2_ub < h₂ 正好對應這兩點 ✔。
- 44 葉 UNSAT：
  - 對每個 O(2) 元素，取各邊一個頂點得到 Σλ_i max_r n_i·Rv_r 的下界；
  - 以 t = tan(θ/2) 乘上 (1+t²) > 0 得到二次式，σ = ±1 涵蓋另一半圈，μ = ±1 涵蓋鏡射；
  - 方向正確（下界為正 ⇒ 放不進）✔。
- **F6（中，形式化缺口）**
  - `quad_pos_sound` 只對**有理數** t 證明，且未在 Lean 中與 `checkLeafPos` 及幾何歸約（Farkas、參數化、包含關係）連起來；這段歸約在 Lean 檔中屬非形式。
  - 我的獨立檢查器以精確 H 在**實數**區間上用頂點/端點判別重新證明每葉為正，補上了「只對有理數」這個缺口；整體歸約由我獨立重推並核對。
- **F7（中，表述）** 受審套件嚴格只證明 T_Q ⊇ H_6.85°，由此得到 t* ≥ 6.85°。要得到宣稱的**嚴格** t* > 6.85°，需要多一點餘量。我以純有理數證明 T_Q ⊇ H_6.8518°，所以 **t* ≥ 6.8518° > 6.85°**，宣稱成立。但這個三角形的方法上限約為 6.8519°，餘量只有約 0.0019°。建議論文明寫此界，並把嚴格性的論證放進驗證器。
- 推論方向：H_t 隨 t 增大（可覆蓋集是上集）。Z* 放不進 T_Q ⊇ H_t，所以 H_t 不是覆蓋，對所有 t ≤ 6.8518° 皆然，因此 t* ≥ 6.8518°。對照：原文 Proposition 6.6 為 t* ≥ 3.6°，原文說其弧 𝒵 無法超過 3.7°；6.85/3.6 ≈ 1.90。

---

## 3. 最終裁決

| 宣稱 | 裁決 | 依據 |
|---|---|---|
| **Open Problem 6.7：t* > 6.85°** | **PASS** | 有限部分 Lean kernel + 兩支獨立 Python 全部通過；實數正性與嚴格性（t* ≥ 6.8518°）由我以精確有理數補齊。附註：Lean 未形式化幾何歸約（F6）；餘量僅約 0.0019°（F7）。 |
| **Sub-0.246：面積 0.2459382633** | **CONDITIONAL PASS** | 有限證書三路獨立確認（受審 Python、我的獨立全葉檢查、Lean 零信任重建且與預建樹逐位元相同）。條件：Keller §4（Lemma 4.2–4.4）的連續歸約對此 K 成立（F5）；Keller 預印本尚未同儕審查。 |
| **Sub-0.2457：面積 0.2456899954** | **CONDITIONAL PASS** | 同上；31,480 葉全數獨立通過，Lean 281 模組重建通過且逐位元相同。條件同上。 |
| **在 Keller §4 前提下是否構成 2026 新紀錄** | **是（條件式）** | 面積 0.2456899954 < Keller 的 0.2463322372…（差 −0.0006422）。以受審兩篇文獻為比較基準時，這是已知最佳上界。我**未**做 2026 年後續預印本的完整文獻檢索，所以「世界紀錄」只能相對於這兩篇成立。 |

## 3a. 第三張證書 K4-09996x（README 的 Compact 欄，2026-12-10 補審）

- 檔案 `cert_keller_09996x_WR.json.gz`：SHA-256 `860989fc…`（解壓後 JSON 是 `10cdf912…`），589,831 bytes。
- 受審驗證器：7,600 葉、15,199 節點，min B = 1.00000008，面積 = 710800194898899718965588223799/2887844419000000000000000000000 = 0.246135210824，diam² = 1.03080328 > 1，7 m 06 s。**PASS**
- Lean 零信任重建（113 模組）：`ALL_PASS=True`，30 m 16 s；公理只有 [propext, Classical.choice, Quot.sound]。主定理證的是 area < Keller，沒有宣稱 < 0.246，與面積相符。**PASS**
- 我的獨立檢查器，每一葉全檢：7,600 葉全部通過，min B = 1.0000000790，分割自 [0,45]² 精確完備。**PASS**
- 裁決：**CONDITIONAL PASS**，條件同樣是 Keller §4。這張證書比 Keller 小 0.0001970，但不低於 0.246。
- README 的數字宣稱（大小、倍數、差值、葉數 −40.0%／−11.8%）都已逐一核算，全部正確。

## 3b. 網路核對（2026-12-10 補做：讀 arXiv 原文與 Keller 的 GitHub Lean 原始碼）

- **Keller（arXiv:2609.21968，僅 v1，2026-09-18）**
  - 上界 7170601298323360123534337/29109471743520000000000000 = 0.2463322372… ✔
  - 上界證書 12,663 葉；壓縮 22,877,184 bytes，即約 22.88 MB ✔。README 的倍數（16.6×／30.2×／38.8×）依此成立。
  - **更正我前面的說法：** Keller 的 Lean 開發**有**形式化連續歸約。`checkCert_universalCover : checkCert c = true → IsUniversalCover Kquad`，docstring 說 compactness、finite-witness、normalization 都在 Lean 內建構。但定理只對他自己那個固定的 `Kquad`。AGPM 的 HYB50 和 K4-09992x 是不同的四邊形，所以 Keller 的 Lean 定理不直接適用；裁決的條件不變。
  - 走向無條件的路徑因此很具體：把 Keller 的 `GeometricSound.lean` 參數化到一般有理四邊形 K（或直接代入 AGPM 的 K），再接上 AGPM 的證書檢查器。
- **README 的「Keller's quadrilateral floor (0.245602)」**：Keller 原文中找不到這個數字。它是 AGPM 自己的說法，公開時不能標成 Keller 的。
- **Panraksa–Wichiramala（arXiv:2611.16204，僅 v1，2026-11-12）**
  - H_t 定義與本審稿一致。
  - 原文凸覆蓋界是 0.2603093，原文也說它不是面積紀錄。
  - Proposition 6.6 與 Open Problem 6.7 的原文只取得摘要層級（未逐字讀到），陳述與本審稿使用的一致。
- **其他文獻**：Deng（arXiv:2609.04591）的三角形凸覆蓋為 0.2578835951…，比 Keller 弱。三篇都只有 v1。在可查範圍內，沒有找到比 0.2463322 更好的凸普適覆蓋上界。引用追蹤（Google Scholar 等）未逐一檢查。

## 4. 建議修正（不影響裁決）

1. 把接觸方向存入證書 JSON（F3）。
2. 驗證器以顯式 raise 取代 `assert`（F1）。
3. 修正雜湊標籤：驗證器輸出與 AGPM 網站 `cases.json` 的 `gzip_sha256`（F2）。
4. Lean `checkContactDirs` 補半平面條件（F4）。
5. OP67：Lean 中把 `quad_pos_sound` 推廣到實數，並連到 `checkLeafPos`；論文明寫 t* ≥ 6.8518° 與方法上限（F6、F7）。
6. 若要宣稱無條件紀錄：需形式化或由人工審稿確認 Keller §4 對一般四邊形 K 的適用性（F5）。
