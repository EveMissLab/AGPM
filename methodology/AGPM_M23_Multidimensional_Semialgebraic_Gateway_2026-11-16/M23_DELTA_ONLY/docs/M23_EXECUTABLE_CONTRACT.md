# AGPM–M23｜多維半代數投影與完整覆蓋證書可執行契約

**日期：** 2026-11-16。**父基準：** AGPM–M22 `a7f959297973b8638e5ee7103ab8c5cf80b42b4d`。

## 1. 語言及範圍

來源是二或三維有理**閉**基底盒，再附一條非空有界**半開**實纖維 $z\in[L,U)$。原子均是具有理二次基底多項式係數的 $A(x)z+B(x)<0$ 或 $\le0$；可附至多三條不含 $z$ 的同型基底原子。最多三條纖維原子，每個輸入多項式的總次數至多二。來源可為三或四維，**不支援**一般 $z^2$ 或更多纖維。

## 2. `PROJECT`：逐點等價的完整符號析取

對全部纖維係數產生負、零、正符號層；在每層按符號把約束轉成正分母的上下界。上界與下界每一對依嚴格性產生 $<$ 或 $\le$ 基底多項式。所有分支的析取對**任意基底賦值**與存在合法 $z$ 等價；本模式的 `truth` 必須為 JSON `null`。不宣告所有基底點都可行。

## 3. `GLOBAL_INCLUDED`／`GLOBAL_DISJOINT`

基底的每個軸必須由確切有理切點完整覆蓋；所有子胞都用閉盒，包括共同邊界。

- `GLOBAL_INCLUDED`：每一胞必有一條被精確 Bernstein 包絡證明全部條件皆真的投影分支。
- `GLOBAL_DISJOINT`：每一胞、每一條投影分支必有一個被精確 Bernstein 包絡證明處處為假的條件。
- 語義分別是 $\forall x\in B\ \exists z\in[L,U):\Phi(x,z)$，以及 $\forall x\in B\ \neg\exists z\in[L,U):\Phi(x,z)$。

這是**在宣告的有界閉基底盒上**的全域證書，不是整個無界 $\mathbb R^n$ 的證明。Bernstein 判準是充分非必要；無法認證時一律 `UNKNOWN`。

## 4. `UNIFORM_WITNESS`／`SOURCE_WITNESS`

`UNIFORM_WITNESS` 需要一個精確有理 $z_*$，在每個盒上重新驗證**原始**基底及纖維不等式，證得整個 $B$ 上的共同來源見證。

`SOURCE_WITNESS` 需要一個精確有理來源點 $(x_*,z_*)$，證得來源非空，不可冒充全域包含。

## 5. JSON 及可信核心

- source schema：`agpm-m23-parametric-fiber-source-v1`。
- receipt schema：`agpm-m23-glued-geometric-certificate-v1`。
- source SHA-256：UTF-8、`sort_keys=True`、compact separators、LF 結尾的 canonical JSON。
- `independent_checker.py` **不**匯入 `producer.py`；從來源獨立重推全套條件、覆蓋、Bernstein 證書和真值型別。
- `poly.py` 是兩端共用的低層精確有理多項式／Bernstein 算術可信部分，尚未經 Lean／Coq 機械證明。
- M22 上游源碼及證書的驗收與本輪新證書**分開**；M23 不宣稱已可直接接納任意 M22 CAD receipt 作為語義等價葉節點。

## 6. 資源與拒絕規則

每軸最多四段基底切格、全基底最多 32 個閉盒；每來源最多 27 個符號分支；係數以 canonical `Fraction` 字串編碼且位元長度最多 160。任何未列完的符號分支、網格缺口、偽造全域旗標、嚴格上端點的假見證、錯誤係數或超出預算的輸入必須拒絕或回報 `UNKNOWN`。`SOURCE_REJECTED` 與 `UNKNOWN` 不可互換。

## 7. Windows 驗收及研究隔離

在 M22 `a7f9592` 上建立獨立 Git worktree；解壓 M23 ZIP，使用 `-RepoRoot` 對祖先提交與 11 筆 M22 原始 SHA-256 逐位元組核對；`-FullHistory` 會另呼叫未修改 M22 的 Windows 一鍵全量驗收。M23 不自動 push、commit 或 merge，不改動 Moser、RH、BSD、`main`。

`RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`、`COMPLETE_MULTIVARIATE_QE=false`。
