# AGPM-M11 — 離線增量整合說明

從已驗收本地 `feat/agpm-m10-multifiber-quantifier-plans`（commit `17fa79a`）派生：`feat/agpm-m11-budgeted-plan-selection`。請只複製本 ZIP 的 `M11_DELTA_ONLY/` **內容**到現有倉庫根目錄，不以 `FULL_REFERENCE_M0_M11/` 覆蓋本地樹；不修改 `main`、`paper/` 或 M0～M10 歷史證據。不使用 GitHub Actions。

Windows Python 3.14.5：

```bat
python scripts\verify_agpm_m11_delta_manifest.py
run_m11_windows_local.bat
python scripts\profile_agpm_m11.py
```

**驗證範圍**：M0～M11 全部單元測試、M11 50 筆獨立證書與位元組重播、14 個增量 payload SHA-256；M11 驗證會重新生成 M11 的證據，舊版證據保留不動。離線 Checker 不依賴 M11 producer，但延用 M10 已獨立核查的精確算術規則。成本比較只代表本案例的工作代理與單機探索性計時，不是端到端加速證明。

ZIP 同時附完整離線參考樹供比較，正式整合只用 `M11_DELTA_ONLY/`。原稿公式只用 `$...$` 與 `$$...$$`。
