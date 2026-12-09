# AGPM–M26｜證明責任傳播、假設解除與可重播定理證書：可執行契約

**日期：** 2026-11-18。**唯一父基準：** M25 GitHub `947a6fe66ddb2b4a89751c7fc35e725d54c89c47`（已驗收）。

## 1. 舊版語義與擴充範圍

本版本不改寫 M25 的 M13／M15／M22／M24 語義嵌入，僅將**完整接受的 M25 原版證明圖**作為 M26 的 `M25_NATIVE` 葉節點。35 份上游 `.py` 精確來源以 SHA-256 逐一釘選，須能由原版 `agpm_m25.independent_checker.verify` 重播；外層雜湊或 `proof_status` 字串本身不足以證明數學內容。

一個 M26 節點包含且僅包含 `id, rule, deps, payload, params, claim`；`claim` 由 `formula` 與 `open_assumptions` 構成。來源命題繼承 M25 的有型別 `literal`, `and`, `implies`。節點依拓撲順序給出，依賴皆須出現在先前節點。

## 2. 精確推論規則

| 規則 | 前提數 | 實際語義 | 假設上下文 |
|---|---:|---|---|
| `M25_NATIVE` | 0 | 以原版 Checker 重播全張 M25 證明圖 | 原版 `open_assumptions` 重新綁定至 `本節點ID::舊假設ID` |
| `ASSUME_LITERAL` | 0 | 建立未證明、但型別正確的符號命題 | 新增本節點 ID |
| `ALIAS` | 1 | 同一命題直接重用 | 不變 |
| `AND_INTRO` | 2～8 | 全部前件的有序合取 | 上下文聯集 |
| `AND_ELIM` | 1 | 取指定序號的合取分量 | 不變 |
| `IMPLIES_INTRO` | 1 | 將指定且開放的假設放入前件 | 僅解除該假設 ID |
| `MODUS_PONENS` | 2 | 蘊涵前件須型別化完全相同 | 上下文聯集 |
| `CONCORDANCE` | 2 | 僅合併完全同型的命題 | 上下文聯集 |

`ASSUME_LITERAL` 不提供原始命題的實證，因而不得被直接算為無條件已證定理；只有合法引入假設條件的蘊涵或取得其他獨立前提，才可能形成 `CLOSED`。M25 局部假設 ID 須名稱空間化，避免不同子證明意外同名解除。

## 3. 證明責任狀態

對任一節點 $v$，Checker 重新導出公式 $\varphi_v$ 與假設 ID 集合 $\Gamma_v$，驗證申報的 `claim` 嚴格一致。

$$
\Gamma_{\mathrm{AND}}=\bigcup_i\Gamma_i
$$

$$
\Gamma_{\mathrm{IMPLIES}}=\Gamma_p\setminus\{h\},\quad h\in\Gamma_p
$$

根節點 $r$ 輸出 `CLOSED` 若且唯若 $\Gamma_r=\varnothing$；否則 `CONDITIONAL`，並必須攜帶每一未解除假設的精確型別公式。不得聲稱 `CONDITIONAL` 為獨立無條件定理。

## 4. 定理核心抽取與「最小」的限定意義

M26 對指定根節點採**固定規則依賴前提閉包**：包含根節點，以及所有前提邊可反向到達的祖先節點。原圖中每一節點（包括不進入輸出的節點）均須先通過合法性驗證。

抽取後的 `export` 只包含這個閉包，保持原有拓撲順序、完整原生葉、來源及所有必要見證。出口 Checker 在**不讀取原圖**的條件下，以同一推論檢查器重新執行完整精簡證明。

此核心對**固定節點、固定規則、固定依賴邊**的刪除操作是唯一且必要的；不代表跨其他演算法、其他證明圖或替換規則的**全域最少節點證明**，也不代表語義上的最小假設集合。

## 5. 發行資料結構與雙重檢查

正式完整圖：`agpm-m26-obligation-propagation-proof-core-v1`；演算法識別：`M25_NATIVE_SEQUENT_DAG_FIXED_PREMISE_REPLAYABLE_CORE`。

正式出口：`agpm-m26-theorem-proof-core-export-v1`，包含 `nodes`, `root`, `root_claim`, `proof_status`, `assumption_ledger`, `minimality`, `scope_guards`, `parent_graph_sha256`, `export_sha256`。內容 SHA-256 使用原始 M24／M25 統一的 canonical JSON 編碼。對象欄位必須全型別精確一致；`true` 不能冒充整數 `1`。

兩層驗收規則為：

1. 完整圖的每個節點都須重算、逐層傳播責任，再核對根命題與假設帳本；重算 `graph_sha256` 不授與任何語義權限。
2. 抽取出口的每個節點再次完整重算，核對它是原圖固定依賴閉包、來源雜湊與根命題一致。

## 6. 資源與可執行判準

- 完整 DAG 最多 2,048 節點，依賴入度最多 8，完整圖原版 M25 原生葉最多 48。
- 邏輯公式深度最多 20；原 M25 來源與實數算術上限仍受該原版 Checker 約束。
- 原版 M25 的 35 份可信程式來源封存為 byte-identical vendor；本地 `verify_parent.py` 驗證祖先鏈與原始來源字節。
- 無解的語義翻譯、缺少原生證書、循環、偽造前提、偷換假設、錯誤根命題、錯誤抽取節點皆拒絕；不自動視作原始命題為假。
- 研究界線：`RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`、`COMPLETE_MULTIVARIATE_QE=false`、`GLOBAL_SHORTEST_PROOF=false`。

有限測試、壓力來源與有理點抽樣不是通用數學定理的證明。可信數學部分包含 M25 原版 Checker 及 M26 額外命題演算規則，尚未在 Lean／Coq 中完整形式化。
