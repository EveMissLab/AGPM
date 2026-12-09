# AGPM × Moser commit 6052996：獨立審計小包

本包是針對使用者 GitHub 分支的**只讀審計結果**，不是原倉庫的更新，也不替代任何 GitHub formal source、Lean kernel 或外部審查。

`AUDIT.md`：正式 UTF-8 Markdown 審計與新精確負向定理。

`verify_independent.py`：純 Python 標準函式庫、`fractions.Fraction`，重建 Broadworm4 和 ADS-R03 的兩組八邊形截面族，不匯入 AGPM 原程式。

`results.json`：執行上述程式的驗收輸出。

`MANIFEST.sha256`：本包除清單本身外所有正式檔案的原始位元雜湊。

執行：

```bash
python verify_independent.py
sha256sum -c MANIFEST.sha256
```

本包引用 GitHub commit `605299624ed787b4f91af1094e69189a135df6ab` 和 2021 年 Wetzel 扇形普適定理。沒有寫入或變更遠端 GitHub 分支。
