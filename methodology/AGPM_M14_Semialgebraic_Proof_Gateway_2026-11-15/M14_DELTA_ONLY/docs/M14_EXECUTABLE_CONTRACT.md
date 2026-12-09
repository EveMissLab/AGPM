# AGPM–M14｜半代數幾何證書可執行契約

**基準：** AGPM–M13 `13e8dbbe6e1483a26d220d7ed5fcb748988b4c67`。本包為**新增檔案**，不覆蓋 M13、Moser W3、RH–R20 或 `main`。

## 1. 來源 JSON

```json
{
  "schema": "agpm-m14-semi-source-v1",
  "source_id": "EXAMPLE",
  "theory": "REAL_SEMIALGEBRAIC",
  "scope": "ALL_REAL_VECTORS",
  "dimension": 1,
  "source_constraints": [],
  "projection": [[{"exp": [1], "coeff": "1"}]],
  "target_constraints": [[{"exp": [2], "coeff": "1"}]]
}
```

來源多項式 `p(x)` 由 `[{"exp": [...], "coeff": "正規有理字串"}]` 表示，項按指數向量字典序嚴格遞增。零多項式用 `[]` 表示，常數 $c$ 的指數向量全零。所有來源不等式統一使用 $g_i(x)\ge0$，所有目標不等式 $h_j(y)\ge0$；投影由多項式 $F_i(x)$ 組成，**不**隱含可逆或單射。

## 2. Receipt JSON

```json
{
  "schema": "agpm-m14-semi-proof-receipt-v1",
  "source_sha256": "sha256-of-canonical-compact-source-json",
  "mode": "GLOBAL_INCLUDED",
  "claim": "ALL_SOURCE_FEASIBLE_POINTS_PROJECT_INTO_TARGET",
  "proof": {"derivations": [[]]},
  "scope_guards": {
    "rh_proved": false,
    "grh_proved": false,
    "bsd_proved": false,
    "general_nonlinear_theorem": false,
    "lean_coq_checked": false,
    "complete_quantifier_elimination": false
  }
}
```

此 JSON 只示範欄位，不是有效非零多項式證書。實際有效證書請讀 `fixtures/*.json`。

### 2.1 多項式非負的預序項

一個 `term` 是：

```json
{"subset": [0, 2], "squares": [{"weight": "1/3", "poly": [{"exp": [0], "coeff": "1"}]}]}
```

`subset` 是不重複、升序的來源條件編號（0 起），`squares` 是非空正權重有理平方和。`subset=[]` 表示常數乘積 $1$。每個 `subset` 在同一個預序證書中最多出現一次。

### 2.2 四類證書

- `GLOBAL_INCLUDED`：`proof.derivations[j]` 是第 $j$ 個目標回拉多項式 $h_j(F(x))$ 的完整來源預序表示；恆等式逐係數核對。成功證明對所有來源可行實數點，目標約束成立。
- `GLOBAL_DISJOINT`：`proof.terms` 是對來源 $g_i$ 與回拉目標 $h_j(F)$ 的合併條件族建立的 $-1$ 預序恆等式。成功證明不存在來源點同時滿足來源及目標。
- `SOURCE_WITNESS`：`proof.source_point` 是規範有理來源點，逐項檢查來源與目標的非負條件。
- `INCLUSION_COUNTEREXAMPLE`：同為原始來源點，來源條件全部通過且至少一條目標非負約束**嚴格失敗**。

這裡 `GLOBAL_INCLUDED` 並**不**保證來源非空；`GLOBAL_DISJOINT` 並**不**判斷來源本身是否有點；`SOURCE_WITNESS` 並**不**證明全域包含。所有資料源均在來源位置重新驗證，像點不等於來源見證。

## 3. 完整性與類型安全

- 僅支持 $1\le n\le3$，來源限制最多 5，目的限制最多 3，投影座標 1～3。
- 來源／目標輸入多項式總次數不超過 4，投影不超過 3；平方中多項式總次數不超過 6。
- 每個來源或 SOS 平方多項式至多 40 個非零單項式，每個證書至多 24 個預序項，每個預序項至多 8 個平方。
- 精確有理數輸入最高 192 位數；衍生多項式限制最多 1,800 個項、總次數最多 24、係數位數最多 1,024。
- 禁止浮點暗轉、非規範分數、重複單項式、負 SOS 權重、`True` 冒充整數、未知資料欄、未支援的理論名稱或模糊 `proof=true`。
- SHA-256 對來源 JSON 以 `json.dumps(..., sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf-8')` 計算。
- `REJECTED` 表示這筆證書不符合規格或驗證失敗，不宣稱原命題必假；來源論域以外的情況不自動推理。

## 4. 獨立核驗與證明地位

`src/agpm_m14/independent_checker.py` 不匯入 `producer.py` 或 `arith.py`。來源多項式回拉與所有乘加都獨立重算；提交的多項式等式若不一致，直接 fail closed。此為精確有理算術演算法的受限 Checker，不是 Lean／Coq 已證內核；無法取代學術同行對程式演算法與數學引理的審查。

### 4.1 本地預驗收

```powershell
powershell -ExecutionPolicy Bypass -File .\M14_DELTA_ONLY\scripts\run_local_validation.ps1
```

### 4.2 Windows 來源驗收

先從 M13 `13e8dbb` 建立**獨立 Git worktree**，不要使用處於 Moser W3 的主工作樹。確認 M13 在祖先鏈且來源位元組吻合，再從獨立封包根目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M14_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "D:\path\to\AGPM-M14-worktree"
```

腳本及其子程式只讀取 `RepoRoot`，驗收日誌可另行保存；它不自動切換分支、覆蓋、提交、合併或推送 GitHub。

## 5. 受限可靠性論證

對非負條件 $b_i(x)\ge0$，任意由非負 SOS 乘以若干 $b_i$ 後求和的多項式在共同可行域上非負。若此多項式恰等於回拉目標 $h_j(F(x))$，則目標約束對所有來源可行點成立；若恰等於 $-1$，共同可行域不存在。來源點證書則直接由逐項代入證得。**這是足夠性，而非完整搜尋或一般不可判定性之消除。**
