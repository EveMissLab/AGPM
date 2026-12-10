> **Public edition note (2026-12-10).** This README is the original text from the private repository. The `paper/` folder it lists is withheld from this public edition. The "314 unit tests" figure is out of date: M0–M12 have 680 tests, and M0–M28 about 4,300. The independent audit of every milestone is in [../audits/2026-12-10/methodology-audit.md](../audits/2026-12-10/methodology-audit.md); runnable demonstrations are in [../demos/](../demos/README.md).

# AGPM (Algebraic-Geometric Proof Methodology)

幾何代數證明方法論（AGPM）正典研究論文、演算法化契約與離線有限條件域證書驗證系統。

## 專案架構

- **`paper/`**：AGPM 01 至 12 篇完整理論正典論文（Markdown 原稿）。
  - `AGPM_01_從量化敘述到幾何證明_主體範疇與證明架構.md`
  - `AGPM_02_幾何幾何特徵與集合論定義解析.md`
  - `AGPM_03_幾何軸向化與同構建構法.md`
  - `AGPM_04_無界無限與多維幾何語義.md`
  - `AGPM_05_無限維矩陣的子空間投影與時空結構.md`
  - `AGPM_06_幾何矩陣系統的自由度降維與可判準性.md`
  - `AGPM_07_法規的幾何模型：無窮級數與幾何約束.md`
  - `AGPM_08_可展矩陣：TCGCT與TCGQT的幾何對應.md`
  - `AGPM_09_基於無限時空的幾何對應：外展內展幾何效應.md`
  - `AGPM_10_無窮維矩陣與法規的自然映射.md`
  - `AGPM_11_幾何證明系統：可移植條件式幾何特徵與標準範本.md`
  - `AGPM_12_法規修訂與評斷標準：位移干涉檢查與新架構建議.md`
- **`src/eml_t2a/agpm/`**：AGPM 演算法化核心模組（純 Python 標準函式庫、有理數 `Fraction` 精確運算、Machin 級數認證 $\pi$ 上下界）。
  - M0：`core.py`（半開直積胞、Machin 級數 $\pi$ 界、二維內外環域幾何分類）。
  - M1：`m1_formula.py`、`m1_prover.py`、`m1_checker.py`（受限幾何公式語言、證明樹與證書生成器、獨立規則檢查器）。
  - M2：`m2_bridge.py`、`m2_checker.py`（精確來源驗證與符號式幾何搬運、外環至開圓盤內環之徑向同胚引理符號轉化、跨表示獨立檢查器）。
  - M3：`m3_types.py`、`m3_micro.py`、`m3_checker.py`（微觀 $\pi$ 環胞、L1 射影方向座標、多中心漣漪交域、凸權重距離變異數排除與獨立檢查器）。
  - M4：`m4_joint.py`、`m4_checker.py`（格子、M1 邏輯公式與 M3 多中心微觀環胞之聯合約束證明、AND 必要 Band 縮域、有理切點半開格二分、符號式 H 搬運與獨立檢查器）。
  - M5：`m5_search.py`、`m5_checker.py`（2–6 維有理半開超矩形自適應搜尋、全維有理仿射條件與低維幾何聯合約束、自動選軸二分、子盒覆蓋驗證與獨立檢查器）。
  - M6：`m6_fibers.py`、`m6_checker.py`（有限明示纖維量詞演算：五種量詞順序 ALL_PAIR / NO_PAIR / SOME_PAIR / SOME_ALL / ALL_SOME、分段常值有理見證選擇、纖維代入與分割驗證獨立檢查器）。
  - M7：`m7_continuum.py`、`m7_checker.py`（實數連續區間纖維量詞演算：五種量詞階梯涵蓋、連續半開區間 $[a,b)$、有理仿射截面候選產生、二元切剖與獨立檢查器）。
- **`tests/`**：單元測試套件（`test_agpm_m0.py`～`test_agpm_m7.py`，共 314 項單元測試）。
- **`scripts/`**：離線驗證與證據產生重播腳本（`run_agpm_m0.py`、`run_agpm_m1.py`、`verify_agpm_m1_bundle.py`、`run_agpm_m2.py`、`verify_agpm_m2_bundle.py`、`run_agpm_m3.py`、`verify_agpm_m3_bundle.py`、`run_agpm_m4.py`、`verify_agpm_m4_bundle.py`、`run_agpm_m5.py`、`verify_agpm_m5_bundle.py`、`run_agpm_m6.py`、`verify_agpm_m6_bundle.py`、`run_agpm_m7.py`、`verify_agpm_m7_bundle.py`、`verify_sha256_manifest.py`）。
- **`docs/agpm/`**：演算法可執行契約與驗證報告。
- **`evidence/`**：可重播參照證據 JSON。

## 本地離線驗證（不依賴外部網路或 GitHub Actions）

本專案所有驗證均可在本地離線執行：

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests -p "test_agpm_m*.py" -v
python scripts/run_agpm_m0.py
python scripts/run_agpm_m1.py
python scripts/verify_agpm_m1_bundle.py
```

## 重要邊界宣告

AGPM-M0 / M1 僅為有限維、二維幾何條件域之證書檢查器，**不是**通用定理證明器，**不構成**黎曼猜想（RH）或廣義黎曼猜想（GRH）的證明。
