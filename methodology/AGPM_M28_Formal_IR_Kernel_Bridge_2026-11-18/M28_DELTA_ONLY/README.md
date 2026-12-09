# AGPM–M28｜形式化中介表示與 Lean 核心橋接（第一階段）

正式父提交：GitHub M27 **`ebf6050e23c66a68442abcf76f1f8298049f68d3`**，已包含 Windows `p.as_posix()` 測試修補。本包不包含任何形式化數學來源的無條件證明。

## 內容

- `src/agpm_m28/`：不可信 IR 轉換器、Lean source emitter、獨立 IR Checker。
- `vendor/`：M27 原生程式及其 39 份 M26/M13～M25 原始計算核心，共 43 個 Python 檔案；SHA-256 單獨釘選。
- `references/`：M26 原始信任時期、M27 已修補來源 SHA-256 釘選。
- `fixtures/m26_exports/`：13 份真實 M26 精簡證書，所有八條推論規則均有覆蓋。
- `fixtures/m27_pairs/`：3 份 M27 原生跨版本收據。
- `fixtures/formal_ir/`：來源與命題相符的 M28 型別化、保留原生前提的 IR。
- `lean/`：Lean 4.36.0 無 Mathlib 依賴、可由 Lake 載入的邏輯規則與 13 份逐節點導出 theorem。
- `rocq/`：未經編譯的第二後端純邏輯對照。
- `scripts/`：決定性重播、舊版驗證、偽證測試、父版釘選及 Windows Lean kernel 入口。
- `paper/`：完整 UTF-8 LF Markdown 研究原稿。

## 目前驗收狀態

**本環境已通過 Python 獨立檢查與重播；Lean 未安裝、未執行 `lake build`／`lake check`。** 生成的 Lean 原稿是需要正式編譯的候選定理，不能標記已核驗。即便本地 Lean 通過，該定理也是在明示的 M25_NATIVE 前提下成立，並沒有宣告來源幾何命題已證明。

請依 `docs/WINDOWS_LOCAL_ACCEPTANCE.md` 執行本地全歷史及 Lean 核驗。本包不執行 Git commit、push 或 merge。
