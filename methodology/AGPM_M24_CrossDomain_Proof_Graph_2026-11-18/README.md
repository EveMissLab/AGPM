# AGPM–M24｜跨域證書組合、來源語義轉譯與可信證明圖

本發行是 AGPM–M24 的**新增式研究封包**，父版本為已通過 Windows 驗收並推送的 GitHub 提交 `8154257dc567b3ca9f8195c2afa4c8a699ec0416`（AGPM–M23）。**不覆寫 M0–M23**，不自動推送、合併或修改 GitHub。本封包並不證明一般 CAD、通用量詞消去或任何 RH／GRH／BSD 猜想。

## 新增的可執行研究

- `M24_DELTA_ONLY/src/agpm_m24/`：受限 M22↔M23 來源語義嵌入、五規則型別化 DAG、獨立 Checker、候選生成器。
- `M24_DELTA_ONLY/vendor/`：19 份完整 byte-pinned M20／M21／M22／M23 來源檔（需在本地 worktree 對照父版）。
- `M24_DELTA_ONLY/fixtures/`：20 個實際的 M22 來源及對應 M23 證明模式。
- `M24_DELTA_ONLY/evidence/`：20 張五節點來源證明圖、1 張 11 節點跨來源合取圖、來源索引、對抗重播收據。
- `M24_DELTA_ONLY/tests/`：321 個單元／對抗測試，包含重算 SHA 後的偽造推論。
- `M24_DELTA_ONLY/paper/`：正式 UTF-8 LF Markdown 論文（唯一數學分隔符 `$...$`、`$$...$$`）。
- `M24_DELTA_ONLY/docs/`：執行契約、證明責任、可信邊界及 Windows 驗收規範。
- `SHA256_MANIFEST.json` / `verify_release.py`：跨平台 POSIX 相對路徑排序的發行校驗。

## 本環境重播（Python 3.13.5，標準函式庫）

```bash
export PYTHONPATH="$PWD/M24_DELTA_ONLY/src:$PWD/M24_DELTA_ONLY/vendor"
python -m unittest discover -s M24_DELTA_ONLY/tests -p 'test_*.py' -q
python M24_DELTA_ONLY/scripts/check_independent.py
python M24_DELTA_ONLY/scripts/check_determinism.py
python M24_DELTA_ONLY/scripts/check_stress.py
python M24_DELTA_ONLY/scripts/verify_parent.py
python M24_DELTA_ONLY/scripts/validate_canonical_math.py
python verify_release.py
```

## Windows 3.14.5 最終驗收

以 GitHub 父版提交 `8154257` 建立隔離 worktree，於解壓本封包的根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M24_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M24" -FullHistory
```

`-FullHistory` 先跑新增 **321** 項測試與來源、SHA 校驗，再在原始工作樹對 M23 的完整 `-FullHistory` 重播 M0～M23 既有 **2,855** 項；預期合計 **3,176** 項單元測試。Windows 結果以你的本地驗收紀錄為準，不可將此模型容器預驗收冒充 Windows 實測。

## 明示數學邊界

M22 一次量化 `(x,y)` 的 `EXISTS`，M23 `GLOBAL_INCLUDED` 是 $\forall x\,\exists z$，兩者**不可一般互換**。M24 僅在受限語言中嵌入來源，並從 M23 的不同證書**有限定地**推出 M22 的存在性或不存在性；既有 M22 Checker 仍需獨立重算。`PROJECT` 只有逐點等價，不會被升級成全域真值。

此版本只直接接合 M22、M23 已驗收 Checker；M13～M21 的其他證書沒有獲得新的通用語義接口，仍須各自審核。
