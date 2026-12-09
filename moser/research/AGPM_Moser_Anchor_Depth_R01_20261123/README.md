# AGPM × Moser × Kakeya R01｜中心錨點—深度—臨界截面（2026-11-23）

本封包以 **UTF-8／LF Markdown 原稿**為正式正典。聊天畫面不是 canonical source。

## 主要檔案

- `paper/AGPM_Moser_Anchor_Depth_Critical_Sections_R01_20261123.md`：完整獨立論文，含已證定理、反例、條件式臨界截面命題與未閉合義務。
- `references/historical/`：2025 原始兩篇、2026-07 非公理化兩篇及審計、2026-07 掛谷—Moser 橋接、2026-11-23 KT-R00；**逐位元保留原稿**。
- `code/check_r01.py`：標準庫 `Fraction` 精確驗算有限示例，非全實數證明器。
- `tests/test_r01.py`：31 項有限回歸測試。
- `certificates/exact_demo.json`：精確有理數計算收據。
- `code/validate_source.py`：UTF-8、LF 與唯一 canonical LaTeX delimiter 的檢查器。
- `code/verify_package.py`、`MANIFEST.sha256`：來源驗證。
- `code/make_zip.py`：相同來源位元可重建一致 ZIP。
- `VALIDATION_REPORT.json`：實際驗收狀態與證據界線。

## 自行重播

使用 Python 3.10+，不需要第三方套件：

```bash
python3 code/check_r01.py --verify
python3 -m unittest discover -s tests -v
python3 code/validate_source.py paper/AGPM_Moser_Anchor_Depth_Critical_Sections_R01_20261123.md
python3 code/verify_package.py
```

## 嚴格的驗收邊界

本稿已完成簡單幾何定理、有限交集性緊緻橋接、限制凸截面族的最小值存在性之**文字解析證明**；Python 只檢查有限精確算例、證書內容及檔案完整性，**不宣稱 Lean kernel 形式化**。

本稿**沒有**證明任意非圓形截面族有共同普適高度，也沒有證明其中某個截面達到原始 Moser 蟲問題的全球最小面積。W81 及後續固定九點模型的帳本，本稿均未修改。

Python 執行期間自行生成的 `__pycache__`／`.pyc` 是暫存物，不屬於 source archive，亦不列入不可變來源清單。
