# AGPM–M15｜代數實根隔離、精確邊界與一維實閉域量詞證書——可執行契約

**研究日期：** 2026-11-15  
**研究基線：** AGPM–M14 `7a62526c8a4f621ca07e3a66f3a2dceaedb71290`，其父分支來自 M13 `13e8dbb`。  
**資料型別：** 全部輸入係數與端點為 canonical 有理數字串；數學 canonical 公式只用 `$...$`／`$$...$$`。  
**證明地位：** 有界資源的純 Python 參考實作；Sturm、Euclid 與實數多項式連續性是可信的標準數學引理。未經 Lean/Coq 形式化。  
**禁用推論：** 不代表一般多變數量詞消去、不代表 RH／GRH／BSD 證明，也不代表任何未支援的幾何投影保真。

## 1. M15 來源 schema

```json
{
  "schema": "agpm-m15-univariate-source-v1",
  "source_id": "IRRATIONAL_EXISTS",
  "variable": "x",
  "domain": {"lower": null, "upper": null, "lower_closed": false, "upper_closed": false},
  "atoms": [ {"coeffs": ["-2", "0", "1"], "relation": "="} ],
  "formula": {"atom": 0},
  "quantifier": "EXISTS"
}
```

`coeffs=[a_0,...,a_d]` 表示 $\sum_{k=0}^{d}a_kx^k$，高次首係數必非零，零多項式只許 `["0"]`。所有係數必是 `str(Fraction)` 格式、分子及分母至多 64 位元，拒絕浮點與 `True` 冒充整數。每原子最高 6 次、至多四個原子、原子總次數至多 16；額外可有兩條有理端點條件。

`relation` 僅接受 `<`,`<=`,`=`,`!=`,`>=`,`>`。布林 AST：`{"atom":i}`、`{"all":[...]}`、`{"any":[...]}`、`{"not":...}`；最大深度 12、最大節點 128、單節點最多八個子節點。

`domain.lower` 與 `domain.upper` 可為 null（表示無界）；null 端點必搭配 `closed=false`。若兩端有限，要求嚴格 lower < upper；原型不接納零寬單點域。開閉端點皆以來源語義判定而非格點採樣。

## 2. 標準演算法

令輸入多項式與有理端點邊界的非恆定乘積為 $H$，刪除所有重複根以得 $P=H/\gcd(H,H')$，並正規化成首一多項式。若 $H$ 為常數，令 $P=1$。根界選擇

$$
B=1+\max_{0\le k<d}|a_k/a_d|,
$$

若 $d=0$ 令 $B=1$。因此所有 $P$ 的實根位於 $(-B,B)$。建立標準 Sturm 鏈 $P_0=P$、$P_1=P'$、$P_{k+1}=-\operatorname{rem}(P_{k-1},P_k)$，嚴格端點非根時，$N(a,b)=V(a)-V(b)$ 是該區間的**不同實根數**。

生成器用有理切點對根進行遞迴二分；切點若恰好為根則選不同的有理分點，拒絕把根當切點。每個最終 `(left,right)` 開區間包含恰好一根、端點都不是根、寬度至多 $1/64$。程式設定分裂深度 360、分裂事件 15,000 與最多 20 個真根的資源門檻；遇到極端分離距離必須報錯／UNKNOWN，不得把預算不足宣稱為來源無根。

對每個隔離根 $\alpha_i$，使用 $\gcd(P,g_j)$ 的 Sturm 根數判定 $g_j(\alpha_i)=0$；若不是零，則 $g_j(\alpha_i)$ 的符號等於其隔離區間左端點的符號，因原多項式任何其他零點都會成為 $P$ 的根。對根間開胞選擇合法有理點，所有原子及有理端點的符號在整個開胞保持不變。

由這些根胞與開胞覆蓋整條實數線後，逐胞核對來源域、布林式與量詞。`EXISTS` 真時輸出可信來源根胞或開胞位置；`FORALL` 假時輸出可信反例胞；其餘情形有完整符號圖排除所有反例／見證。注意根胞提供的是**代數實數隔離證書**而非隨意捏造的有理見證值。

## 3. Receipt schema 與可信檢查

```text
schema: agpm-m15-sturm-receipt-v1
source: 完整原始來源
source_sha256: 對排序精簡 UTF-8 JSON + LF 的 SHA-256
method: SQUAREFREE_STURM_EXHAUSTIVE_REAL_LINE_SIGN_DECOMPOSITION
proof.global_squarefree: 精確首一平方自由多項式
proof.root_bound: 全域 Cauchy 上界 B
proof.root_intervals: 全部不同實根的有理隔離開區間
proof.cells: 交錯的 open_gap / algebraic_root 符號、域內標記與公式真值
result.quantifier: EXISTS 或 FORALL
result.truth: 嚴格 bool
result.decisive_cell_index: 若結論需要來源見證／反例，指出唯一 index；否則 null
scope_guards: 所有未聲稱結果均為嚴格 bool false
```

`src/agpm_m15/independent_checker.py` **不匯入** `producer.py` 或 `adapter_m14.py`，使用不同的稀疏次數字典重新進行有理多項式加乘除、Euclid GCD、squarefree、Sturm 鏈與每段根數計算；不相信提交的 `root_count`、`signs`、布林 `truth`、`decisive_cell_index`。

以下情況直接拒絕：根區間漏根或重疊、根位於端點、假零根、篡改多項式、錯誤開閉端點、錯誤來源 SHA、用布林值冒充有理數、假裝外部形式化完成，以及任意附加不受支援的欄位。

## 4. 與 M14 的語義綁定

M14 的原生來源為 `agpm-m14-semi-source-v1`，source dimensions 1～3。本輪**只接受來源維度恰為一、投影座標數恰為一**的子語言，其他情況必須拒絕，不可先降維再假稱仍保存全稱真值。

在此子語言內，來源 $g_i(x)\ge0$、投影 $y=F(x)$、目的限制 $h_j(y)\ge0$，可精確轉為 M15 對全部實數的語句

$$
\forall x\in\mathbb R:\quad
\left(\bigwedge_i g_i(x)\ge0\right)\Longrightarrow
\left(\bigwedge_j h_j(F(x))\ge0\right).
$$

對不符合次數／原子數預算者拒絕，不改寫近似。`adapter_m14.py` 只產生翻譯；`adapter_checker.py` 使用另一套多項式字典計算重新組合 $h_j\circ F$，再呼叫 M15 獨立 Checker。M14 既有 SOS 收據並非此轉換的輸入前提，因此這是一條與 M14 正性證書可互相比較的**獨立一維判定路線**。

來源快照位於 `references/M14_SOURCE_SNAPSHOTS.json`，八份 M14 一維來源的原始檔 SHA-256 與 GitHub M14 分支版本釘選於 `references/M14_UPSTREAM_PIN.json`。沒有真正原始檔時不得只靠快照假稱「Windows 上游已驗收」。

## 5. 執行

在解壓封包根目錄：

```powershell
powershell -ExecutionPolicy Bypass -File .\M15_DELTA_ONLY\scripts\run_local_validation.ps1
```

對照實際 Git 工作樹，建議從 M14 commit `7a62526` 建獨立分支後執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M15_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M15" -FullHistory
```

`-RepoRoot` 使驗收增加 M14 祖先鏈與 8 份 M14 正典 SHA、8 份原始 M14 fixture 位元組核對。`-FullHistory` 必須存在原始工作樹才執行 M14、M13 及 M0～M12 的原始測試。腳本不修改工作樹、不切換分支、也不推送 GitHub。

## 6. 數學地位與界線

M15 對成功完成的來源，利用經典 Sturm 理論取得**實數域上的精確全稱／存在結論**，不是有限格點實驗。它不是通用 CAD，也不接受任意外層自由參數、嵌套量詞、代數係數、一般三維非線性投影或無窮維約束。尤其 `EXISTS=true` 只代表原**來源語言**中確實存在實數見證，不意味著可透過非單射幾何摘要唯一反推來源資料。

所有 Python 測試只能驗證這份參考實作的有限案例；Sturm 根數與符號圖可靠性仍以經典數學定理及程式審計為基礎，並未由 Lean/Coq 連同執行程式共同形式化。
