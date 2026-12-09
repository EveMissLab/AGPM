# AGPM × Moser｜FBE-R04 自足交叉審計與有限族擴充包

- 日期：2026-11-24
- 主稿：`AGPM_Moser_FBE_R04_Independent_All_O2_Obstruction_and_21_Curve_Extension_20261124.md`
- 研究性質：獨立攻擊 FBE-R03 的精確 12 頂點凸包，建立新的 39 葉全 $O(2)$ 不可放置證書，再生成可精確放置 21 條曲線的 11 頂點新凸包。
- 父 ZIP：`parent/AGPM_Moser_FBE_R03_SelfContained_Reply_20261124.zip`（原封不動，SHA-256 `4e62c487732074177de4c3b7c06e355e4dc4a8c71ff933487abd61c19f51f9bb`）。
- 關鍵開放義務：無限曲線族普適性、全域最小面積、等號剛性與唯一性，均 **未證明**。

## 檔案地圖

- `certificates/CERTIFICATE_FBE_R04.json`：39 個 Farkas–Cayley 區間葉、全 $O(2)$、穩健排除餘量。
- `certificates/PLACEMENT_FBE_R04.json`：兩條新增鏡像曲線的精確放置及 21 條曲線凸包。
- `code/verify_r04.py`：**唯一的正式獨立驗證器**，純標準庫、無浮點、無搜尋器依賴，從父版 ZIP 直接重建其 19 條曲線與原放置。
- `code/propose_certificate.py`、`code/propose_placement.py`：候選證書產生器，非信任根；前者用 NumPy 導引葉見證但全部精確有理輸出。
- `code/numeric_geometry.py`、`code/numeric_local_probe.py`、`code/numeric_expand.py`：探索用數值搜尋來源，須安裝 `requirements-optional.txt`；數值本身非證明。
- `code/render_figures.py`：用實際精確證書座標繪製圖表，須安裝 matplotlib。
- `figures/`：父版與本輪實際形狀對照；39 葉四張圖表的區間覆蓋。
- `handoff/GEMINI_CROSS_REVIEW_R04.md`：供 Gemini 完全獨立反審的任務。
- `tests/test_r04.py`：19 項正向／破壞性測試；`verification/` 保存父版及本輪實際重播記錄。
- `MANIFEST.sha256`、`code/verify_package.py`：整包來源完整性與 UTF-8 LF 原稿驗收。

## 最短重播

在解壓的根目錄直接執行：

```bash
python code/verify_r04.py
python -m unittest discover -s tests -p 'test_*.py' -v
python code/verify_package.py
```

如需額外重產正式證書（非必要，需 NumPy）：

```bash
python -m pip install -r requirements-optional.txt
python code/propose_certificate.py
python code/propose_placement.py
python code/verify_r04.py
```

正式證書檢查與 19 項 unittest **均不需要 NumPy／SciPy／Shapely／網路／GitHub**。本包不會修改使用者任何 GitHub 分支。
