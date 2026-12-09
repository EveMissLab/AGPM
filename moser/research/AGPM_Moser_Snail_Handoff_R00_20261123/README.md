# AGPM × Moser Snail Container — Gemini Handoff R00

**研究定位**：假說 / 可重播數值探測 / 非全球 Moser 最優性證明。

完整數學研究規格：`AGPM_Moser_Snail_Hypothesis_Gemini_Handoff_R00_20261123.md`。

## 本地執行

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python src/snail_probe.py --angles 12 --grid 6 --output results/benchmark.json --figure figures/candidates.png
```

所有放置搜尋結果以 `FOUND_SAMPLE` / `NOT_FOUND_IN_SAMPLE` 區分。`NOT_FOUND_IN_SAMPLE` **不是** `UNSAT`；`FOUND_SAMPLE` 尚須理性與完整數值誤差核查，更不是普適容器證明。

正式文件 UTF-8 LF；保留原始 `$...$` 和 `$$...$$` 分隔符，不進行任何 Unicode-escape round-trip。

研究來源鏈參考 AGPM GitHub `605299624ed787b4f91af1094e69189a135df6ab`（唯讀）。
