# AGPM × Moser W16｜Closed-Cell Sample-Fiber Completion

**正式研究原稿：** `docs/agpm/AGPM_MOSER_W16_FORMAL_SOURCE_2026-11-18.md`，UTF-8 LF。  
**父基準：** W15 提交 `9e64fad1888f9cbed5219621ba77566cb9970314`。  
**原生父收據：** `0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec`。

## 數學結果與證據等級

W16 在 W3 原始 1,089 條三點粗網格字典上，保留 W14 的 364 條兩兩排除與 W15 的 48 條共享中間取樣點二次排除，為剩餘 677 條逐一建立精確有理取樣點見證，並由獨立程式重算。517 條所選見證在兩個方格內部，其餘 160 條所選見證需要閉合方格邊界。**僅在允許邊界平手的集合值最近取整模型中，才構成完整來源分類。**

W16 不修改 W15 已認證的八邊形與放置證書，不新增面積下降。原生 W15 父證書重播須在已安裝 AGPM-M1 的 Windows 工作樹另行執行；W16 來源檢查器本身不以父證書的存在冒稱父版本已重播。

## 本地安全安裝

先在 `<WORKSPACE>\AGPM` 提交並保留已驗收的 W15，再從提交 `9e64fad` 建立：

`feat/agpm-moser-w16-closed-sample-fibers`

解壓封包後，在封包根目錄執行：

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

預設為 dry-run；安裝器必須先核對原生 W15 收據摘要、14 個精確檔案的 SHA-256、目的路徑與不覆寫限制。不要把 M13–M22 ZIP 放入 W16 提交。

## Windows 3.14.5 原生驗收

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w16_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

也可以帶 `-Quick` 跳過 W0–W15 的全量回歸，但**不能**跳過 W15 父證書重播、W16 收據生成、W16 新測試與獨立重播。正式完整驗收預期為既有 1,132 項加上 W16 新增 95 項，共 **1,227 項**；本封包生成時未在 Windows 執行，不預先聲稱已通過。

驗收完成後，可依既有本地代理提交 14 個增量檔案與第 15 個生成收據，並將 W16 分支推送至 GitHub。正典、RH、BSD、M13–M22 及 `main` 保持不動。

## Linux / 不含 AGPM-M1 的獨立預驗收

在含有 W0–W15 來源程式的模擬工作樹，先執行 `run_agpm_moser_w16.py` 生成來源收據，再執行 W16 的 95 項測試與 `verify_agpm_moser_w16.py`。此流程**不等於** Windows 原生 W15 父證書重播。預驗收記錄見 `evidence/AGPM_MOSER_W16_LOCAL_SMOKE_SUMMARY.json`。

## 明確不能宣稱

- 沒有新的 Moser 競爭性面積上界、下界或最優性證明。
- 沒有證明 160 條邊界見證對任意確定性 tie-break 都合法，也沒有證明這 160 條不可能具有其他內點來源。
- 沒有進行原生 M15–M22 CAD／Lean／Coq 核查。
- 沒有自動修改 GitHub、提交、推送或合併任何分支。
