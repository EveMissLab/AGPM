# AGPM–M25｜有型別條件圖規則表

| Rule | Deps | 來源／語義要求 | 結論及假設處理 |
|---|---:|---|---|
| `ASSUME_M15` | 0 | M15 source parser；帶符號 literal | 傳入命題，新增假設 ID |
| `M15_NATIVE` | 0 | 原版 M15 independent checker | 自來源重算帶符號真值，無假設 |
| `M22_NATIVE` | 0 | 原版 M22 independent checker | 自來源重算帶符號真值，無假設 |
| `M13_NATIVE` | 0 | 原版 M13 checker 接受 `GLOBAL_WITNESS`／`GLOBAL_DISJOINT` | 一維仿射來源存在／不存在，無假設 |
| `M24_NATIVE` | 0 | 原版 M24 整張圖閉合；根為 cross-verified existential，且與唯一 M22 native leaf 一致 | 單一 M22 存在性帶符號命題，無假設 |
| `M15_TO_M22` | 1 | 完整源翻譯；x 有界閉，dummy y 非空；同一量詞 | M22 的等價帶符號命題；上下文不變 |
| `M22_TO_M15` | 1 | 同前，逆向來源逐字對照 | M15 的等價帶符號命題；上下文不變 |
| `M13_TO_M15` | 1 | 一維線性有序合取；精確身份投影；M13 原生已核驗 | M15 `EXISTS` 帶符號命題；上下文不變 |
| `CONCORDANCE` | 2 | 兩個 formula 型別化完全相等 | 相同 formula；上下文聯集 |
| `AND_INTRO` | 2～4 | 全部前提都已檢查 | 合取命題；上下文聯集 |
| `IMPLIES_INTRO` | 1 | 假設 ID 已在該前提的 open_assumptions | 解除該一個假設，輸出蘊涵 |
| `MODUS_PONENS` | 2 | 第一前提為蘊涵，第二前提恰為其前件 | 後件；上下文聯集 |

M24 原版的 `CONJUNCT_INDEPENDENT` 與 M23 的 `PROJECT` 本身並未錯誤，但**不能**被當成一個 M22 `EXISTS` 帶符號來源事實。M13 `FINITE_AUDIT` 亦不通過 M25 的仿射實數存在性葉白名單。
