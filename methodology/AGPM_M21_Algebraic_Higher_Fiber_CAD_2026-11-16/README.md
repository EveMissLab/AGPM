# AGPM–M21｜Quadratic-Algebraic Base & Higher-Fiber Exact CAD Certificates

**日期**：2026-11-16。**父版本**：AGPM–M20 `0114f9eb0c19f9a332abdef1fe053c4a4c042740`。

本版只追加 M21 研究，保留 M20 的來源語義與 17 個原版驗收結果。主要新功能是：在高次（$y$ 次數最高四）的垂直纖維上，使用不可約二次實代數基底 $\alpha$，在 $\mathbb Q(\alpha)[y]$ 進行嚴格 GCD、Sturm 根隔離、代數截面符號與邊界核對。

- **正式原稿**：`M21_DELTA_ONLY/paper/AGPM_M21_二次代數基底高次纖維與精確符號決定證書_正式UTF8.md`
- **Producer**：`M21_DELTA_ONLY/src/agpm_m21/producer.py`，不具備可信結論地位。
- **獨立 Checker**：`M21_DELTA_ONLY/src/agpm_m21/independent_checker.py`，不引用 producer；重建全部來源、根、符號胞與量詞。
- **受限代數可信核心**：`M21_DELTA_ONLY/src/agpm_m21/quad_field.py`。尚未完成 Lean/Coq 機械形式化。
- **M20 byte-pinned reference**：`M21_DELTA_ONLY/src/agpm_m20/` 六份未修改的原 M20 Python 模組與 `references/M20_UPSTREAM_PIN.json` 共 34 筆來源 pin；不替換 parent 的原始程式。
- **固定證據**：`M21_REFERENCE_RECEIPTS.json`（42 個認證證書）、`M21_CASE_INDEX.json`（4 個 UNKNOWN）、`M21_STRESS_FALSIFICATION.json`（只作否證）。
- **Windows 驗收**：`M21_DELTA_ONLY/scripts/run_local_validation.ps1` 與 `docs/WINDOWS_LOCAL_ACCEPTANCE.md`。

## 本版定量結果

| 項目 | 數值 |
|---|---:|
| M20 原來源 | 21 |
| M21 新來源 | 25 |
| 全部來源 | 46 |
| 獨立驗收成功 | 42 |
| 明確 UNKNOWN | 4 |
| M20 原版路由 | 17 |
| 二次代數提升路由 | 25 |
| M20 原 UNKNOWN 升級 | 1 |
| 新路由代數基底根地址 | 52 |
| 新路由垂直根隔離地址 | 289 |
| 新路由符號胞 | 743 |
| M21 新單元／對抗測試 | 238 |
| M0–M20 歷史測試 | 2216 |
| 預期 Windows 全量 | 2454 |

## 離線預驗收（標準 Python）

在本 ZIP 解壓後的封包根目錄：

```bash
export PYTHONPATH="$PWD/M21_DELTA_ONLY/src"
python -m unittest discover -s M21_DELTA_ONLY/tests -p 'test_*.py' -q
python M21_DELTA_ONLY/scripts/check_independent.py
python M21_DELTA_ONLY/scripts/check_determinism.py
python M21_DELTA_ONLY/scripts/check_stress.py
python M21_DELTA_ONLY/scripts/verify_parent.py
python verify_release.py
```

對 Windows 3.14.5 加上 M0～M20 全歷史測試，請執行 `-FullHistory` 版本。預驗收不等同 Windows 驗收。此 ZIP 內沒有外部二進位依賴、也不會呼叫遠端 GitHub 寫入操作。

## 已知不可跨越的研究邊界

本版不能證明一般 CAD、一般實閉域量詞消去、任意高次代數基底、泛型高次重複因子或共同因子，以及 RH、GRH、BSD。`UNKNOWN` 不是 false。對有限測試所謂 PASS，只表示在本文明示的數學假設、精確演算與可信核心下能重播證書，而非機械化公理級證明。
