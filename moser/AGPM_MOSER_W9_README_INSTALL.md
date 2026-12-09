# AGPM × Moser W9｜只增不改本地安裝說明

## 研究版本

- W9 名稱：**Joint Normal, Support, and Pathwise Translation Certificates**。
- 上游：W8 主證書 SHA-256 `f36c97b978988f729b51cf84008fda365df7dee6d6797da6d93920bbd0d47645`。
- W8 完整重播收據 SHA-256：`f33e005959a02aa6129de8e0ba49fa689c14a5f10e44bbdb818ce0d5b7c87827`。
- 後繼父分支：`feat/agpm-moser-w8-rational-normal-tilts`（須先完成 W8 提交）。
- 建議新本地分支：`feat/agpm-moser-w9-joint-facet-translation`。
- 不依賴網路，不呼叫 GitHub Actions，不修改 AGPM 正典、RH 或 M13–M16 ZIP。

## 安裝方式

1. 將已完成 Windows 驗收的 W8 新增檔案與 `evidence/AGPM_MOSER_W8_REFERENCE_REPLAY.json` 提交，**明確排除**本地未追蹤的 M13–M16 ZIP。
2. 從 W8 最後提交建立上述 W9 本地分支。
3. 解壓本 ZIP。於 ZIP 解壓根目錄執行：

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

4. 在 repo 中執行完整驗收：

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w9_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

若只想先跑 W9 自身測試，可加 `-Quick`；不加參數預設為 W0–W9 全量回歸，較耗時。

5. 通過後才提交 **13 個增量檔案與 1 個新收據** `evidence/AGPM_MOSER_W9_REFERENCE_REPLAY.json`；不建議在未驗證前推送遠端。

## 證書說明

- W9 主實驗：1089 條路徑、17 個有理候選、1939 個 AGPM-M1 中點證書。
- 目錄受限實驗：1089 條路徑、4 個候選、2003 個 AGPM-M1 中點證書，**不**宣稱目錄已窮盡。
- 兩者都以精確有理數與區間包絡作保守幾何驗證。
- `EXHAUSTED` 限於宣告的字典及候選幾何目錄，不等於一般 Moser 最佳化；也不代表所有角度已窮盡。
- W9 檢查器獨立重建角度區間、法向、面積、全部平移不等式以及 M1 中點證書，不匯入 W9 產生器。
- W3 的連續曲線逼近仍是解析引理，尚未 Lean／Coq 完整形式化。

## 增量安全性

安裝器會檢查父收據與 13 個檔案的 SHA-256，確認沒有同名目標、拒絕任何符號連結/不安全路徑，預設只做 dry-run。`--apply` 以排他新檔模式安裝，若中途失敗會刪除已新增的檔案。這不是原有 Git 檔案的修改或遠端推送。
