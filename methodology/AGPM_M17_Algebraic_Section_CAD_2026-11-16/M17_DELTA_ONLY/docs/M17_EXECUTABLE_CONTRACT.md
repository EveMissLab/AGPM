# AGPM–M17｜可執行證書契約

**版本：** 2026-11-16，M17 v1.0

**父版本：** `feat/agpm-m16-vertical-affine-cad`，提交 `8c7c479e5f51c35463c543242ffda8ea13967eb9`。

**正典：** 此文件與論文使用 UTF-8、LF、僅 `$...$`／`$$...$$` 數學分隔符。

## 1. 可接受輸入

- 原始來源 schema 繼承 `agpm-m16-vertical-affine-source-v1`，不得擅自修改來源中 `a`、`b`、`formula`、`quantifier` 的數學意義。
- 每個原子是 $a_i(x)y+b_i(x)$，其中 $a_i,b_i$ 在 $x$ 上至多三次；最多六個原子。
- 允許有限 `all`、`any`、`not` 布林語法，允許共同 `EXISTS` 或共同 `FORALL`，不可假造混合量詞證書。
- 定義域為有理端點開／閉／半開實數區間，可無界；零多項式與零化垂直纖維須獨立處理。
- 原始有理數只接受 canonical `Fraction` 字串與有限位元上界，不接受浮點、`NaN`、Unicode 近似字元。

## 2. M17 保留的 M16 上限

- 投影因子至多 36、投影次數和至多 27、整體平方自由投影度數至多 27。
- 每份來源最多 18 個實臨界根，單根有理區間寬度不超過 $1/128$。
- 每份來源所有提升胞總數不超過 1050。若根細化預算超出，回報 `UNKNOWN` 或失敗，不猜測結論。
- 對 $y^2$、一般 $y$ 二次或更高次、真正多量詞前綴，直接拒絕來源。

## 3. 發行收據

`agpm-m17-algebraic-base-vertical-cad-receipt-v1` 必須包含：

`schema`、`source`、`source_sha256`、`method`、`proof`、`result`、`scope_guards`。

`proof` 必須包含：

`projection_factors`、`global_squarefree`、`root_bound`、`x_root_intervals`、`x_cells`。

每個 `x_root_intervals` 必須有 canonical `left`、`right`、數值型別為整數 1 的 `root_count`。隔離區間不重疊，全部根數總和必須等於原始平方自由多項式的全實根數。

`x_cells` 交替包含 `open_x` 和 `algebraic_x_section`。後者不得偽造浮點 `x_sample`，而是以 `root_index` 指向一個已審計的唯一代數根。垂直根以 `vanishing_equation_ids` 標記；同根項目須合併。其 `open_y` 必須附有理 `y_sample`，且 Checker 檢查它真位於所宣稱的開胞。

`result.truth` 必須是真正 Python `bool`，`result.decisive_cell` 必須與 Checker 重新選出的第一個具體來源真值或反例胞一致。 `False` 與 `0` 不可混同。

## 4. 可信邊界

- `producer.py` 可引用只讀 M16 producer 作為候選構造。
- `independent_checker.py` 不得引用 M17 或 M16 的 producer；基於只讀 M16 獨立 checker 的稀疏有理代數重建。
- M15 的交叉核查器只證明一維全域投影根數，不會被升級為已證完整二維 CAD。
- `SHA256` 只是來源完整性與決定性檢查，無法取代 Sturm 數學引理或代數定理獨立審稿。
- Python 3.13.5 模型環境預驗收與 Windows Python 3.14.5 實機驗收分別記錄，不能互冒。
- 所有篡改來源、遺漏根、重合根分組錯誤、符號胞造假與證明地位提升，必須拒絕。

## 5. 歷史隔離與本地驗收

本輪只新增 `M17_DELTA_ONLY/` 封包文件，不修改 M0～M16 正典、Moser 工作樹、RH 分支或 `main`。本地 `-FullHistory` 模式依序重播 M17、M16、M15、M14、M13、M0～M12 原始測試及來源檢查，並比對上游 11 個檔案 SHA-256。

正式聲稱：**受限二維垂直仿射 CAD 已能精確處理無理實代數臨界基底根。** `RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`。
