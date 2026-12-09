# AGPM–M24｜可信證明圖推論規則登錄表

| 規則 | 必要前提順序 | 核心輸出 | 拒絕條件 |
|---|---|---|---|
| `M22_NATIVE` | 無 | 由原始 Checker 核查的 `M22_EXISTS`／`M22_FORALL` | 類型錯、來源證書失敗、掛載任何前提 |
| `M23_NATIVE` | 無 | 由原始 Checker 核查的 M23 來源語義 | 原生證書失敗、模式或 scope 偽造 |
| `M23_TO_M22_EXISTS` | `[M22_NATIVE,M23_NATIVE]` | `M22_EXISTS` | 來源嵌入不合法、M22 `FORALL`、M23 `PROJECT`、錯誤全域解讀 |
| `M22_TO_M23_NONEMPTY` | `[M22_NATIVE,M23_NATIVE]` | `M23_NONEMPTY` | 任一來源錯、原始 M22 非 `EXISTS` |
| `EXISTENTIAL_CONCORDANCE` | `[M22_NATIVE,M23_NATIVE,M23_TO_M22_EXISTS,M22_TO_M23_NONEMPTY]` | `M24_CROSS_VERIFIED_EXISTENTIAL` | 兩條橋非同一對原生前提、真假不合或 SHA 不一致 |
| `CONJUNCT_INDEPENDENT` | 2～8 個已完成的 `EXISTENTIAL_CONCORDANCE` | `M24_INDEPENDENT_CONJUNCTION` | 跨來源重複、排序錯誤、引用非完成證書、圖節點過量 |

**規則不是可任意互換的字串。** Checker 逐個檢查前提來源的節點種類、連線方向、來源範圍、結論型別以及所有實際內容。名稱或 SHA 相同不足以新建任何推論。

**輸出保守性：** `M23_GLOBAL_DISJOINT` 推出 M22 `EXISTS=false`，並非推出「M22 Checker 拒絕證書」。真假結論與證書有效地位是兩個獨立維度。
