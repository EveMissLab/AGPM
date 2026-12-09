# AGPM–M15｜代數實根隔離、精確邊界與一維實閉域量詞證書

**基線：** [M14 已驗收 GitHub 提交 `7a62526`](https://github.com/kakon77777-commits/AGPM/commit/7a62526c8a4f621ca07e3a66f3a2dceaedb71290)。本研究與 RH–AGPM、BSD × RH、AGPM–Moser 分支隔離。

本輪把 M14 的受限 SOS／預序「充分證書驗證」延伸成**一實數變數、具有理多項式、布林公式與一個封閉量詞**的精確判定。使用平方自由多項式與 Sturm 鏈隔離全部實根，包括無理根與重根；為原子多項式與來源區間端點計算完整符號胞；對每一個隔離根使用 GCD 與 Sturm 根數核驗符號；最後判定 `EXISTS`、`FORALL` 並給出來源見證或反例胞。

新增 **M14 一維多項式投影來源適配器**，僅接受 `dimension=1` 且 `projection` 為一個多項式的來源，獨立重建目的多項式回拉，計算來源全稱包含的精確真值。不將二／三維 M14 來源暗自投影到一維。除了獨立 Checker，還有獨立 Adapter Checker。

## 包含內容

- `M15_DELTA_ONLY/paper/`：完整繁體中文正式 UTF-8 Markdown 原稿（唯一 canonical 數學 delimiter 為 `$...$` 與 `$$...$$`）。
- `M15_DELTA_ONLY/docs/`：演算法、語義、來源合同、證書型別及幾何域接入清單。
- `M15_DELTA_ONLY/src/agpm_m15/`：來源證書產生器、Sturm 獨立 Checker、M14 適配器與獨立適配 Checker。
- `M15_DELTA_ONLY/fixtures/`：30 份已取得確切真值的參照來源。
- `M15_DELTA_ONLY/evidence/`：30 份原生 M15 收據、8 份 M14 語義轉換收據、測試原始日誌和驗收報告。
- `M15_DELTA_ONLY/references/`：M14 原始一維來源快照、M14 祖先 SHA 與原始檔案位元組釘選。
- `M15_DELTA_ONLY/scripts/`：重播、獨立核查、M14 父版本 SHA／祖先鏈檢查與 Windows 一鍵驗收。
- `SHA256_MANIFEST.json`、`verify_release.py`：全發行檔案 SHA-256、LF／UTF-8 與 canonical math source 核查。

## Windows 本地預驗收

```powershell
powershell -ExecutionPolicy Bypass -File .\M15_DELTA_ONLY\scripts\run_local_validation.ps1
```

## 與 AGPM 整合

建議由 `feat/agpm-m14-semialgebraic-proof-gateway` `7a62526` 建立**獨立 worktree**：

```powershell
git -C "<WORKSPACE>\AGPM" worktree add -b feat/agpm-m15-sturm-univariate-quantifier "<WORKSPACE>\AGPM-M15" 7a62526
```

解壓後從 M15 封包根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M15_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M15" -FullHistory
```

這個流程不會直接改動 Git，也不會自動 push 或 merge。新增檔案全部位於 `M15_DELTA_ONLY/`；不要用 ZIP 中的檔案覆寫既有 M14 或 Moser W4 的研究內容。

**限制：** 只有當完整根胞被驗證後，才能宣告來源域的實數量詞結果；未完成的隔離、超出資源預算、未支援的多維來源或公式都必須 fail closed。此版本不是 Lean/Coq 已證程序，也不是一般多變數 CAD／完整量詞消去或 RH、GRH、BSD 猜想證明。
