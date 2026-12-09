# AGPM–M24｜可信與隔離邊界

1. **不可信生產器。** `agpm_m24.producer` 只提出候選圖。獨立 Checker 不匯入它，亦不信任 Producer 的 `CERTIFIED` 字串或 `graph_sha256`。
2. **已釘選的父版 Checker。** `vendor/agpm_m22/independent_checker.py` 與 `vendor/agpm_m23/independent_checker.py` 必須逐位元組對照 Git M23 父工作樹的原始來源。必要的 M20/M21 數學低層實作亦一併 pin；不是用現在網路上的主分支替換。
3. **新語義小核心。** `semantics.py` 中的仿射係數抽取、dummy 軸嵌入與型別比對，及 `independent_checker.py` 中的規則判定，共同構成新增的可信數學程式碼；尚未獲 Lean／Coq 形式化。
4. **圖雜湊不是數學證明。** 即使攻擊者重新計算全部 SHA，篡改來源、邊或結論仍須由原版 Checker 與 M24 規則拒絕。
5. **量詞不可交換。** M23 全域包含是 $\forall x\,\exists z$；M22 `FORALL` 是 $\forall x\,\forall y$。不同量詞不能因其幾何標籤而合併。
6. **正典來源是 UTF-8 原檔。** 公式只用 `$...$` 或 `$$...$$`；不得把 UI 渲染或 Unicode 公式符號當作原始碼重新提交。
7. **有限否證不是證明。** 321 項測試、100 份重封裝偽證、1,800 個有理樣本只構成工程查核；若隱含信任核心本身存在錯誤，有限測試不保證找到它。
8. **分支不干擾。** M24 以 `8154257` 建新 worktree；腳本唯讀回歸 M23，無 commit、push、merge、reset 操作。不改 Moser、RH、BSD 或 `main`。

狀態：`GENERAL_CAD=false`、`LEAN=false`、`RH=false`、`GRH=false`、`BSD=false`。
