# AGPM–M25｜證書語義介面擴充、條件化證明圖與跨模組可信組合：可執行契約

版本：2026-11-18。父基準：AGPM–M24 `46144a6bcf695b1b91702a38b354898630812162`。

## 來源與形式化界線

本版提供三條**明示且受限**的來源接口：

1. `M15 → M22`：M15 的一元有理多項式來源，僅接受有限非空閉區間、至多三個原子及每個原子 $x$ 次數不超過二。保持原始公式樹與 `EXISTS`／`FORALL`，按原係數建立 $y$ 無關的 M22 多項式，新增恰為 $[0,1)$ 的非空纖維；本橋接是量詞保真的等價翻譯。
2. `M13 → M15`：M15 的 `EXISTS`、單原子或有序合取、至多三個有理仿射 `<=`／`>=` 原子，閉有界 $x$ 區間。M13 的來源只用一維 `REAL_AFFINE`、身份投影、精確兩條區間約束與逐原子目標半空間。只允許 M13 `GLOBAL_WITNESS` 或 `GLOBAL_DISJOINT`，分別建立有／無來源見證的帶符號存在命題；不接受 `FINITE_AUDIT` 或缺少非空性條件的包含性推論。
3. `M24_NATIVE`：只接受原版 M24 已閉合的 `M24_CROSS_VERIFIED_EXISTENTIAL`，其中由原版 M22/M23 Checker 檢查受限存在性嵌入。拒絕以 M24 `CONJUNCT_INDEPENDENT`、M23 `PROJECT` 或其他「檢查通過」作為單一 M22 來源存在性命題。

**M13、M15、M22、M24** 的 native receipt 必須由各自 byte-pinned 原始 independent checker 再次檢查。M24 已內含並調用 M23 原版 checker。M25 不修改原版程式。M25 使用原始、未更動的 M13/M15 vendor，以 SHA-256 與歷史檔案核驗其來源，並由 M24 提交核對 M20～M24 vendor。

## Typed literal 與條件命題

一個原子命題儲存如下：

```json
{"tag":"literal","system":"M15","source_sha256":"<64 lowercase hex>","quantifier":"EXISTS","value":true}
```

`value=false` 的 *literal* 表示已證明原量化來源命題為假，而非「證書無效」。每節點的 `claim` 必須且只能是 `formula` 與 `open_assumptions`。`formula` 允許 `literal`、`and`、`implies` 三種型別，且巢狀深度最多 10。

- `ASSUME_M15`：新增一個假設 ID 及其帶符號的一元來源命題；此規則本身**不提供**來源真值證據。
- `M15_TO_M22`／`M22_TO_M15`／`M13_TO_M15`：以重新推導的確切來源相等性傳輸帶符號命題，保留假設集合。
- `IMPLIES_INTRO`：當前提上下文包含某個已宣告假設時，可以解除該假設，輸出其命題指向前提結論的蘊涵。
- `MODUS_PONENS`：將可檢查的蘊涵及完全相同的前件組合，假設上下文取聯集。
- `AND_INTRO`、`CONCORDANCE`：保留全部前提的開放假設；後者只允許**完全一致**的帶符號命題，不能把來源不同但文字相同視作等價。

根有自由假設時，`proof_status` 必須是 `CONDITIONAL`；無自由假設時必須是 `CLOSED`。**兩者都可被 Checker 驗收為合法推導，但只有 `CLOSED` 允許稱為無條件完成。**

## DAG 與 JSON 精確欄位

```json
{
  "schema":"agpm-m25-conditional-semantic-proof-graph-v1",
  "method":"PINNED_M13_M15_M22_M24_TYPED_SEQUENT_DAG",
  "parent_commit":"46144a6bcf695b1b91702a38b354898630812162",
  "graph_id":"M25_EXAMPLE",
  "nodes":[],
  "root":"FINAL",
  "root_claim":{},
  "graph_sha256":"<64 lowercase hex>",
  "proof_status":"CLOSED",
  "scope_guards":{}
}
```

每個節點欄位固定為 `id, rule, deps, receipt, params, claim`。節點上限 48；依賴只能指向已核驗的前序節點；不接受重複 ID、未知規則、迴圈、孤兒節點、假設 ID 未在上下文、偽造根命題、意外 `True == 1`、非 canonical JSON 來源雜湊。至少一個原生舊版 Checker 與一次真正的語義傳輸必須在根的可達圖中存在。

## 精確數學與資源預算

所有係數均為 `fractions.Fraction` 的 canonical 字串；一律使用歷史原版 parser 的 bit cap，不接受 float。M13 子語言為有理仿射半空間；M15 最多二次 x 多項式；M22 子語言必須全部 y-independent。保留 x/y 邊界的開閉語義，且只引入非空半開 dummy y 域。M25 不宣稱支持一般來源翻譯、任意量詞交換、一般 CAD、Lean／Coq 機械化、RH、GRH 或 BSD 證明。

## 信任與否證

原生 checker、M25 的精確翻譯及有限命題演算構成聲明的可信基礎。SHA-256 只驗證資料完整性，不是語義定理。311 項單元／對抗測試、75 筆壓力來源、1,200 個有理點與 100 份重算 SHA 的偽造圖，均為**有限工程驗證**；未聲稱可代替數學推理的獨立形式化證明。
