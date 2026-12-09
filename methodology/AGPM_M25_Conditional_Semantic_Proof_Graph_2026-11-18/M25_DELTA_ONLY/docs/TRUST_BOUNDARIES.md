# AGPM–M25｜可信核心與可否證邊界

1. 原版 M13、M15、M22、M24 Checker 是明示外部信任依賴；原 M24 自帶 M23 及 M20/M21/M22 模組程式。全部 vendor 不得修改，經逐檔 SHA-256 釘選。
2. M25 的 `semantics.py` 定義**精確來源變換**及量詞語義定理；`independent_checker.py` 獨立實作上下文集合、蘊涵引入、肯定前件、合取、source 判準和圖完整性；producer 不屬可信核心。
3. `ASSUME_M15` 只是合法假設，不是外部世界中已證真的原子。Checker 可驗收開放圖，但不得把 `CONDITIONAL` 說成 `CLOSED`。
4. 原始 receipt 的 status `accepted=true` 不等於該命題為真，若其量詞 `truth=false`，代表已可靠證得「來源原命題為假」，M25 必須使用帶符號命題而非把它當驗證失敗。
5. `CONCORDANCE` 只能對完全一致的原子 formula 進行一致性核對，不提供一般命題間的蘊涵公理。
6. M25 圖頂層的 `graph_sha256` 只防止未授權位元組更改，不證明跨模組翻譯正確。偽造者重算所有雜湊後仍需通過獨立來源解析、原版 Checker 與推論規則。
7. 完全不宣稱通用 CAD、完整多變數量詞消去、任意 M13～M21 統一接口、Lean/Coq 機械證明、RH/GRH/BSD 定理。壓力採樣與有限測試均為尋找反例用途。
