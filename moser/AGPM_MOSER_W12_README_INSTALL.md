# AGPM × Moser W12｜參數仿射平移與三次 Bernstein 連續區間證書

**發行日期：** 2026-11-16  
**父 Git 提交：** `7da5468ac8f4d4d137fae6960b0ad54685c947cc`（W11）  
**父收據 SHA256：** `039039daa13a4ada1dbadf1146e4d97de43044bed7f9b341df1b9c29655142dc`  
**適用 Python：** 3.10+，標準庫，Fraction 有理數精確運算  
**交付格式：** 唯讀 W11 父基準、只新增 W12 delta、UTF-8 Markdown 正典、離線 JSON 收據。  

## 本次成果

W11：61 個角度胞、固定平移，有限字典面積 `2503201126030615304295811/639431752123844143349760`。  
W12：63 個角度胞、參數仿射平移、三次 Bernstein 符號核查；面積 `109989287425132806388766969/28134997093449142307389440`。  
完整案例 1089／1089 條網格路徑，846 條非恆定平移，16 條使用新增角度胞；另有 40 條預算案例。**非最小 Moser 面積或新競爭性上界。**

## Windows 安裝

先確認 W11 分支已提交且工作樹沒有重要未儲存變更。建議從 W11 `7da5468` 建立新本地分支：

```powershell
git -C '<WORKSPACE>\AGPM' switch -c feat/agpm-moser-w12-affine-cayley-translations 7da5468
```

若原本位置有未追蹤的 M13–M19 ZIP，請避免加入 W12 提交；不用移動或覆寫。

解壓 W12 單一 ZIP，於解壓根目錄依序執行：

```powershell
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM'
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM' --apply
```

先執行不寫入的 dry-run，確認 `PREFLIGHT PASS`，才執行 `--apply`。安裝器核查父收據、SHA256 與新增清單，拒絕覆寫原檔案。**不會自動 Git commit、push、merge 或連線。**

完整 Windows 驗收：

```powershell
powershell -ExecutionPolicy Bypass -File '<WORKSPACE>\AGPM\scripts\run_moser_w12_windows_validation.ps1' -RepoRoot '<WORKSPACE>\AGPM'
```

快速驗收（略過 W0–W11 舊測試，但仍核查 W11 父證書、W12 全量新測試與兩份收據）：

```powershell
powershell -ExecutionPolicy Bypass -File '<WORKSPACE>\AGPM\scripts\run_moser_w12_windows_validation.ps1' -RepoRoot '<WORKSPACE>\AGPM' -Quick
```

可選的 M15 實際來源葉節點交叉核查：在完整／快速命令後附上 `-M15Src '<WORKSPACE>\AGPM-M15\M15_DELTA_ONLY\src'`，路徑須含 `agpm_m15\producer.py`。此項**不**代表整份 W12 已由 M15 認證；不支援來源不得近似轉換。

## 檔案範圍與狀態

- `src/eml_t2a/agpm/moser_w12_*`：產生器／精確 cubic 核心／獨立 Checker。
- `scripts/`：W12 生成、獨立重播、來源校驗、Windows 驗收與可選 M15 子證書驗證。
- `tests/`：核心、整合及篡改拒絕測試。
- `examples/`：兩個有理來源案例。
- `docs/agpm/AGPM_MOSER_W12_FORMAL_SOURCE_2026-11-16.md`：正式 UTF-8 Markdown 原稿。
- `evidence/`：Linux 本地預驗收摘要，Windows 生成的收據另行追加。
- `SHA256_DELTA_MANIFEST.json`、`install_delta.py`：只增不改發行完整性與安裝器。

每次 Windows 驗收後請留存 `RECEIPT_SHA256`、輸出日誌與分支提交；只有成功驗收後再由本地代理依既有授權決定是否提交及推送。AGPM M13–M19、RH、BSD 研究與 `main` 不在本包操作範圍內。
