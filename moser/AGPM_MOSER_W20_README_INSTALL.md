# AGPM × Moser W20｜稀疏角度重配置與已執行的支撐面釋放

**父分支：** `feat/agpm-moser-w19-proof-bottleneck-atlas`，Git `89c52f8`。  
**安裝類型：** 僅新增檔案，不覆蓋 W0–W19、AGPM 正典、RH、BSD、M13–M26 或 `main`。  
**發行方式：** 單一 ZIP，內含 `AGPM_MOSER_W20_DELTA_ONLY/`、`install_delta.py`、`SHA256_DELTA_MANIFEST.json`。  
**研究範圍：** 原 W15 677 條路徑之 665 沿用＋12 新 SE(2) 放置，條件性八邊形面積下降；不是 Moser 最優性證明。

## W20 預驗收

此封包不包含原 W15–W19 大型父收據。必須在已完成 W19 的工作樹中執行；父證書由本地 Windows 真實資料來源供應。

1. 先將 ZIP 解壓在 AGPM 專案外部，從 W19 已提交版本建立 `feat/agpm-moser-w20-sparse-reroute-execution` 新分支。
2. 在 ZIP 根目錄執行 `python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"` 乾跑。
3. 執行 `python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply`，只新增檔案。
4. 在 AGPM 工作樹執行：

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w20_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

使用 `-Quick` 可只驗父證書、W20 收據及 W20 新測試，**不能**替代全部歷史驗收。

## 父證書與數學責任

W20 的獨立驗證器不匯入 W20 產生器；重算原 W19 的 32 個角度胞／支撐面局部上界、12 條實際 SE(2) 有理放置的所有支撐不等式及新容器面積。真正原 W15–W19 的重播由 Windows 腳本執行父閘，兩道證明責任不能互相替代。

- 677 條完整來源，原 W14／W15 共 412 條不可能來源排除，W16 完整保留 677 條。
- W20 665 條密集胞沿用原 W15 放置，12 條稀疏胞改用單一精確 Cayley 旋轉及有理平移。
- 面積由 `36041562793343973785749301/12504443152644063247728640` 降為 `76525761345866277859741841/28134997093449142307389440`。
- 保持新的 40 條預算證書與 677 條完整證書的不同認證狀態。
- 全部單元／對抗測試和收據雜湊必須在原生 Windows 重播後才能標記 Windows `PASS`。

**完整正式數學原稿：** `docs/agpm/AGPM_MOSER_W20_FORMAL_SOURCE_2026-11-18.md`。
