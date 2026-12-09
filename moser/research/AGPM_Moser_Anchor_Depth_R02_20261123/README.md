# AGPM × Moser × Kakeya R02｜研究交付

核心論文：`paper/AGPM_Moser_Anchor_Depth_R02_Global_Exclusion_Configuration_Capacity_20261123.md`

本輪處理 R01 已知的**最優性排他證明缺口**。論文自足重建有限強迫蟲形族的精確緊緻性對偶、逃逸長度比例公式，並給出反證與等號唯一性的**條件式**證書規格。這些方法有文獻與前人研究先例，本文不主張已證明 Moser 最優面積或最優形狀唯一。

研究範圍是緊緻凸容器與 `SE(2)` 放置；不可將凸包下界擅自延伸為非凸原始版本。真正非圓形截面可行性、等值下界及等號剛性均未閉合。

研究包含不可變的 R01 ZIP。檢查流程：

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s code -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python code/make_certificate.py --check
PYTHONDONTWRITEBYTECODE=1 python code/validate_source.py
g++ -std=c++17 -O2 code/independent_check.cpp -o /tmp/r02_independent_check && /tmp/r02_independent_check
python code/verify_package.py
```

注意：Python/C++ 程式只驗有限的精確有理幾何例子；解析定理的全量詞仍由 Markdown 中的數學證明承擔。尚未使用 Lean kernel。
