# AGPM–M25｜條件化可信證明圖研究封包

**版本：** 2026-11-18 v1.0。**已驗收父版：** AGPM–M24 `46144a6bcf695b1b91702a38b354898630812162`。

本封包實作《**AGPM–M25：證書語義介面擴充、條件化證明圖與跨模組可信組合**》，對 M13/M15/M22/M24 四種既有證書提供受限且有型別的跨域協作，其中 M24 原版會自行重播 M22/M23 證書。新接口包含 M13→M15 的一維仿射非嚴格來源、M15↔M22 的有界閉一元來源乘積域，以及宣告假設／解除假設的條件證明 DAG。

## 封包索引

- `M25_DELTA_ONLY/paper/`：正式可提交 UTF-8 LF 原稿。此檔為 canonical source；不以聊天渲染畫面當成原稿。
- `M25_DELTA_ONLY/src/agpm_m25/`：不受信任的候選 producer、完全獨立的 Checker、精確語義翻譯程式。
- `M25_DELTA_ONLY/vendor/`：從舊版原始碼逐位元組釘選的 31 份檔案；M13/M15、M20～M24 原版 Checker 及必要依賴。
- `M25_DELTA_ONLY/references/M24_PARENT_PIN.json`：父提交及舊版原始檔 SHA-256 清單。
- `M25_DELTA_ONLY/fixtures/`：31 份有界來源，含 28 份合法證明圖及 3 份未支援來源。
- `M25_DELTA_ONLY/evidence/`：正式證書重播、來源索引、模型環境預驗收及壓力否證收據。
- `M25_DELTA_ONLY/tests/`：311 項獨立 Checkers、來源翻譯與重算雜湊的偽造圖對抗測試。
- `M25_DELTA_ONLY/scripts/`：決定性證書建構、獨立驗證、Manifest、Windows 全歷史驗收。
- `verify_release.py`、`SHA256_MANIFEST.json`：跨平台 POSIX 排序的  SHA-256 原始發行校驗。

## 本環境模型預驗收

- Python 3.13.5：311／311 項新測試 PASS。
- 固定來源：28 份可產生有效圖，分為 24 `CLOSED` 與 4 `CONDITIONAL`；另 3 份保持 `UNKNOWN`。
- 上游原版 M24：321／321 項測試、原 20 張閉合圖及 1 張合取圖、65 筆發行檔案完整性重新核對通過。
- 確定性壓力：75 份來源、1,200 個有理測試點、100 份重新計算 SHA 的偽造圖全部拒絕。
- **模型環境不能宣告 Windows 3.14.5 歷史回歸已完成**，需要在獨立 worktree 驗收。

## Linux／macOS 模型環境預驗收（無 Git 寫入）

```bash
export PYTHONPATH="./M25_DELTA_ONLY/src:./M25_DELTA_ONLY/vendor"
export PYTHONDONTWRITEBYTECODE=1
python -m unittest discover -s M25_DELTA_ONLY/tests -p 'test_*.py' -q
python M25_DELTA_ONLY/scripts/check_independent.py
python M25_DELTA_ONLY/scripts/check_determinism.py
python M25_DELTA_ONLY/scripts/check_stress.py
python M25_DELTA_ONLY/scripts/verify_parent.py
python M25_DELTA_ONLY/scripts/validate_canonical_math.py
python verify_release.py
```

## Windows Python 3.14.5 全歷史驗收

```powershell
# 先在 AGPM 倉庫根目錄獨立建立：
git worktree add -b feat/agpm-m25-conditional-semantic-graph '<WORKSPACE>\AGPM-M25' 46144a6bcf695b1b91702a38b354898630812162

# 將本 ZIP 解壓入新 worktree；以 ZIP 封包根目錄為目前目錄
powershell -ExecutionPolicy Bypass -File .\M25_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM-M25' -FullHistory
```

全歷史模式會先驗證父提交與逐檔 vendor，然後執行 M25 新增 311 項測試及 M24 原版歷史 M0～M24 的 3,176 項測試；預期合計 **3,487** 項。成功後再依你的本地 Git 程序提交至獨立 feature branch。此封包的腳本沒有自動 Git commit/push/merge 行為。

## 嚴格研究邊界

`RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`、`COMPLETE_MULTIVARIATE_QE=false`。M25 是限定來源語言的帶假設推導與跨模組證書協作原型，不是通用定理證明器，也不是 Lean/Coq 機械形式化成果。
