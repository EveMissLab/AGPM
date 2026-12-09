# AGPM × Moser W6｜有理縮放面積下降與固定目錄門檻證書

本封包是 **add-only** 的 W6 增量，父版本為已通過 Windows 驗收的 W5 本地工作樹。正式安裝前請先將 W5（13 個 delta 檔案和 1 份生成的參考收據）提交，確認分支乾淨，然後建立：

`feat/agpm-moser-w6-dyadic-area-threshold`

本次封包不包含 W0–W5 原始碼，不覆寫 AGPM M0–M12／M13／M14、RH-R19／R20 或任何正典文件；不合併 `main`、不自動呼叫網路、CI 或 Git。

## Windows 安裝

將 ZIP 解壓至新資料夾。在**解壓根目錄**執行：

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

`--apply` 將額外產生 13 個新檔案。預檢檔案 SHA-256、路徑安全、無覆寫；重複安裝會拒絕覆寫。安裝過程不會修改舊檔。

接著執行：

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w6_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

包含 W0–W5 全回歸、W6 單元與整合測試，以及 W6 兩組可重播證書的生成與獨立核查。完成後會新增 `evidence/AGPM_MOSER_W6_REFERENCE_REPLAY.json`，此**第 14 個本地生成檔**不包含於 ZIP，驗收成功後才由本地代理決定是否提交。

## 本輪新證書

- 原始底圖：W5 完整 SE(2) 八邊形／1089 條路徑／4 個旋轉區間。
- 主案例：精確等比例縮放 `497/512`，面積 `2145/512 → 529834305/134217728`，相對改善 `15135/262144`（約 5.77%）。
- 嚴格門檻：固定目錄和中點平移規則下，`993/1024` 不能取得 W5 區間證書，`994/1024` 可以；不是任意運動下的不可放置證明。
- 預算案例：僅 3 次二分，也可取得完整 SE(2) 覆蓋證書，但**不得**冒充已定位離散縮放門檻。
- 每份 W6 證書內嵌完整 W5 來源證書，並用 W5 Checker（含 AGPM-M1）獨立重驗。

## 限制

沒有宣稱 Moser 最優性、文獻競爭性新上界、全部任意凸多邊形的最小面積、無限制角度／平移搜尋的完整性，也未完成 W3 解析引理的 Lean 證明。這是以固定底圖、固定角度目錄及有理縮放網格所建立的**受限面積改善證書**。

## 手動指令

```powershell
$env:PYTHONPATH='src'
python -B scripts/validate_moser_w6_source.py
python -B -m unittest discover -s tests -p 'test_moser_agpm_w6_*.py' -v
python -B scripts/run_agpm_moser_w6.py
python -B scripts/verify_agpm_moser_w6.py
```

全部程式使用 Python 標準函式庫，沒有外部套件和雲端服務依賴。編譯快取、工作目錄及檔案生成收據不應被納入 ZIP。
