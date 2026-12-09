# AGPM × Moser FBE-R00 — Independent All-Isometry Cross-Audit R01

本封包不修改 AGPM GitHub。原始來源固定為 `52e685637cc859ca5f9f4efd7ba26aca8807b7d4`。核心證據是針對特定 11 頂點 FBE-R00 精確凸包的**全平移、全旋轉、包含鏡射的精確不可放置證書**，不是一般 Moser 蟲問題的最優性證明。

## 快速離線驗證（Python 標準函式庫即可）

```bash
python code/independent_checker.py
python -m unittest discover -s tests -p 'test_*.py' -v
python verify_package.py
```

27 個二次有理 Farkas 區間葉覆蓋 4 張姿態圖表。全部資料位於 `data/`。檢查器從零重建曲線、面積、外法線、Farkas 抵銷和區間多項式嚴格正值。

## 額外可選工作

```bash
python -m pip install -r requirements_optional.txt
python code/prove_all_se2_unsat.py
python code/independent_lp_crosscheck.py
python code/make_figures.py
```

上列前三項產生器／數值展示皆非正式驗收的必要依賴。正式驗收不得引入 NumPy 或 SciPy。

## 重要邊界

- `CERTIFIED`: 指定四段單位長曲線不能剛體放入 GitHub 鎖定精確凸包及其 `1/3000` 外厚化。
- `CONDITIONAL-PROVENANCE`: 如 GitHub 的 `placed` 原始浮點座標依其實作被捨入到 `1/10000` 網格，原數值凸包亦屬上述厚化範圍。
- `NOT CLAIMED`: 全體曲線最佳容器面積、FBE 自由邊界策略不可能、Lean/Coq 證明。

## 最重要的文檔

- `AGPM_Moser_FBE_Cross_Audit_R01_20261123.md`：正式完整研究。
- `GEMINI_CROSS_REVIEW_HANDOFF.md`：反向審查任務書。
- `data/candidate_adversarial_unit_worm.json`：四段單位長新蟲。
- `data/all_se2_unsat_certificate.json`：全部 27 葉。
- `code/independent_checker.py`：與產生器隔離的驗收器。
- `receipts/verification.json`：獨立檢查結果（產生於封版時）。
- `MANIFEST.sha256`：來源 SHA-256 清單（不含自己）。
