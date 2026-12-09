# AGPM–M24｜跨域證書組合與可信 DAG 可執行契約

**父提交：** `8154257dc567b3ca9f8195c2afa4c8a699ec0416`（M23 已驗收版）。

## 語言、模式及禁止事項

- **M22 子語言：** 僅 `EXISTS`、`all` 的有序純合取或單原子；1～3 個 `<` 或 `<=` 原子；多項式為 $A_i(x)y+B_i(x)$，$x$ 係數次數至多 2；$x$ 定義域須為有限非空閉區間，$y$ 為有限非空左閉右開區間。
- **M23 嵌入：** 基底 $[a,b]\times[0,1]$；第一軸可完整切格，第二軸只有 `[0,1]`；纖維 $[c,d)$；`base_atoms=[]`，全部 `z_atoms` 按 M22 逐係數轉成稀疏有理形式，對虛擬軸的所有指數固定為零。
- **語義：** M22 整體存在量化等價於 M23 嵌入後的整體來源非空；但 M23 的全域包含 $\forall x\,\exists z$ 只**單向**推出整體非空，不能反推，亦不能升級 M22 `FORALL`。
- **允許 M23 證書：** `GLOBAL_INCLUDED`、`GLOBAL_DISJOINT`、`UNIFORM_WITNESS`、`SOURCE_WITNESS`；`PROJECT` 僅供舊版自身回譯，不能支援本輪根真值。
- **不支援：** M22 `FORALL`、布林析取／否定、等式／不等式、非仿射纖維、其他開閉端點、任意 M13～M21 跨域推論、無界尾部。

## 收據形式

正式圖 schema：`agpm-m24-cross-domain-proof-graph-v1`。

頂層必須且只能包含：`schema`、`method`、`parent_commit`、`graph_id`、`nodes`、`root`、`root_claim`、`graph_sha256`、`scope_guards`。

每節點必須且只能包含：`id`、`rule`、`deps`、`receipt`、`params`、`claim`。

支援的節點規則：`M22_NATIVE`、`M23_NATIVE`、`M23_TO_M22_EXISTS`、`M22_TO_M23_NONEMPTY`、`EXISTENTIAL_CONCORDANCE`、`CONJUNCT_INDEPENDENT`。參見 `GRAPH_RULE_REGISTRY.md`。

- 原生葉不得有前提，非原生節點不得偽裝原生收據。
- 每條依賴必須指向此前已經驗收的節點，節點 ID 不得重複。
- 只有 `EXISTENTIAL_CONCORDANCE` 與 `CONJUNCT_INDEPENDENT` 可以是根。
- 所有節點必須從根可達，不能保留未使用的孤立節點。
- 來源 SHA 與圖 SHA 每次按 canonical JSON 原始位元組重算；雜湊不能替代數學證明。
- 嚴格類型檢查不允許 `0==False` 或 `1==True` 的 Python 寬鬆比較替代。
- 至少有一張 M22 與 M23 原版獨立 Checker 接受的葉證書；最多 32 節點。

## 檢查路徑

1. 重新計算圖 SHA、來源及 scope guard；拒絕任何偽造地位。
2. 重播 M22 與 M23 原版 Checker，從原生來源重新導出真值型別。
3. M24 Checker 使用白名單子語言重新生成嵌入來源，逐項比較 M23 實際來源，含全部端點、原子及 dummy 軸。
4. 依固定拓樸順序重算每個結論；`PROJECT`、`FORALL` 及不支援的翻譯不可被用於存在性橋接。
5. 根節點只能由完整的對應前提閉合，全部聲稱與真值型別必須一致。

## 數學與工程地位

`M24_CROSS_VERIFIED_EXISTENTIAL` 表示兩套已驗收 Checker 對受限且語義等價的來源存在命題達成合法一致性驗證。它**不**等於新的通用來源定理證明器；`M24_INDEPENDENT_CONJUNCTION` 的 `all_verified=true` 也**不**表示每個來源命題都是真的。

`RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`、`COMPLETE_MULTIVARIATE_QE=false`、`FORALL_EXISTS_INTERCHANGE=false`。
