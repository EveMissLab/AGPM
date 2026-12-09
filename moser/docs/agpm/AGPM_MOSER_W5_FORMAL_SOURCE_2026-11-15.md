# AGPM × Moser W5 — 一般凸多邊形、連續 Cayley 旋轉區間與精確覆蓋證書

**英文：** AGPM–Moser W5: Rational Convex Polygons, Continuous Cayley Rotation Windows, and Exact Finite-Net Certificates  
**版本：** W5 / v0.1  
**日期：** 2026-11-15  
**研究構想：** Neo.K／EveMissLab；**工程與數學整理：** GPT-6  
**狀態：** BOUNDED EXECUTABLE PROOF SLICE / RATIONAL INTERVAL CERTIFICATE / NO COMPETITIVE NEW MOSER BOUND  
**Canonical Source：** UTF-8 Markdown；數學原始碼只使用 `$...$` 與 `$$...$$`。

## 摘要

在已通過 Windows 本地驗收的 W0–W4 基礎上，W5 將 W4 的「長方形＋有限有理旋轉目錄」推廣為「任意嚴格凸有理多邊形（3–16 頂點）＋正寬度的連續旋轉胞」。對 W3 的有限網格字典中的每條路徑，尋找一個指定半角參數胞與**不隨該胞內旋轉值改變**的有理平移，並以精確有理區間包絡證明所有旋轉值都把路徑送進容器的侵蝕集。代表角度上的頂點另由 AGPM-M1 見證驗算。

W5 的四項固定示範包含完整的 1,089 條路徑 `SE(2)` 八邊形、只核對 40 條的預算案例、有限角度目錄不足案例，以及含反射的 `E(2)` 八邊形。完整主案例的容器面積為 $2145/512$，遠差於已知面積上界，**不是**有競爭力的 Moser 最佳化成果。

## 1. 原始問題與清楚分離的聲稱

對長度至多一的連續可求長曲線 $\gamma$，經弧長參數化並於必要時補常值段，可歸一化為

$$
\gamma:[0,1]\to\mathbb R^2,\qquad \gamma(0)=0,\qquad
\|\gamma(u)-\gamma(v)\|_2\le |u-v|.
$$

W5 研究的有限字典只是此曲線類的保守逼近，不假設字典中的折線本身每條都長度一。更不能只靠通過一組有限樣本就宣布全曲線覆蓋。

W5 可由 Python 核查：1. 有限字典的完全枚舉；2. 對每條被處理路徑尋找符合旋轉區間**全稱**包含條件的胞；3. 所有必要的有理仿射半平面不等式；4. AGPM-M1 代表頂點精確見證。從網格到一般曲線還需使用下一節的數學引理，該引理在原稿中證明，但未於 Lean/Coq 機械化。

## 2. 網格逼近引理及責任歸屬

給定正整數 $n$ 和正有理網格間距 $q$，取 $t_i=i/n$。每個 $\gamma(t_i)$ 的兩個座標就近量化到 $q\mathbb Z$，令 $v_0=(0,0)$ 並在每段對 $v_i$ 線性插值為 $Q$。如果遇到量化中點，可取任一個合法的最近網格值。

對 $u$ 位於相鄰樣本之間，設 $\lambda=n(u-t_i)$。以原始樣本構成的弦線插值 $P$ 滿足

$$
\|\gamma(u)-P(u)\|_2
\le \frac{2\lambda(1-\lambda)}{n}
\le \frac{1}{2n}.
$$

由每個座標量化誤差不超過 $q/2$，插值後有

$$
\|P(u)-Q(u)\|_2\le\frac{\sqrt2 q}{2}\le q.
$$

因此一律有

$$
\sup_{u\in[0,1]}\|\gamma(u)-Q(u)\|_2
\le\varepsilon,\qquad \varepsilon=\frac{1}{2n}+q.
$$

字典枚舉 $v_0=(0,0)$，並限定

$$
\|v_i\|_\infty\le\frac{i}{n}+\frac q2,\qquad
\|v_i-v_{i-1}\|_\infty\le\frac1n+q.
$$

上述不等式直接由原曲線的 1-Lipschitz 性與每座標量化誤差推出；故字典包含所有合法曲線的至少一條量化路徑。字典可以包含額外不可能來自長度一曲線的路徑，這不傷害全稱方向，只會增加計算負擔。

**聲稱限度：** 只有當該字典在指定 $n,q$ 下完成完整枚舉，且每條路徑都通過後述的精確放置條件，才能結合這個引理導出歸一化曲線類的覆蓋結論。若運算預算截斷或角度目錄沒有找到放置，必須停在 `NOT_EXHAUSTED` 或 `FINITE_ANGLE_CATALOG_INSUFFICIENT`。

## 3. 一般凸多邊形的精確誤差侵蝕

令 $K$ 由逆時針排序的嚴格凸多邊形頂點 $a_i=(x_i,y_i)$ 表示，邊向量為 $d_i=(d_{xi},d_{yi})=a_{i+1}-a_i$。對任一點 $z=(X,Y)$，其位於 $K$ 內部的必要充分半平面條件為

$$
d_{yi}X-d_{xi}Y+d_{xi}y_i-d_{yi}x_i\le0
\quad\text{對每一個 }i.
$$

為了在近似誤差下仍確保包含，使用 $\ell_\infty$ 半徑 $\varepsilon$ 的侵蝕條件

$$
d_{yi}X-d_{xi}Y+d_{xi}y_i-d_{yi}x_i
+\varepsilon(|d_{xi}|+|d_{yi}|)\le0.
$$

若該條件對一個點成立，則對所有 $\|e\|_\infty\le\varepsilon$ 皆有 $z+e\in K$。證明來自

$$
|d_{yi}e_x-d_{xi}e_y|
\le \varepsilon(|d_{xi}|+|d_{yi}|).
$$

侵蝕集本身是凸集合，因此只須證折線所有頂點均位於侵蝕集，便能推出整條量化折線在其中。又因剛體運動保持歐氏距離，近似誤差的歐氏上界 $\varepsilon$ 在放置後不變；歐氏球包含於同半徑的 $\ell_\infty$ 球，故原曲線亦被 $K$ 覆蓋。

## 4. 連續旋轉胞：不用浮點的 Cayley 半角表示

令旋轉參數 $t$ 為實數；在有限實數 $t$ 的範圍內，定義

$$
c(t)=\frac{1-t^2}{1+t^2},\qquad
s(t)=\frac{2t}{1+t^2}.
$$

恆等式 $c(t)^2+s(t)^2=1$ 保證

$$
R(t)=\begin{pmatrix}c(t)&-s(t)\\s(t)&c(t)\end{pmatrix}
$$

是保方向的剛體旋轉。這等價於角度 $2\arctan t$，但不需要由程式近似角度或執行浮點三角函數。對 `handedness=-1`，另外對來源座標加入固定反射，這屬於 `E(2)`，不得偽標 `SE(2)`。

給定半角閉區間 $I=[t_0-r,t_0+r]$，其中 $r>0$，計算

$$
U_{\min}=\min_{t\in I}t^2,\qquad
U_{\max}=\max_{t\in I}t^2.
$$

$U_{\min}$ 在區間跨越零時為零；其餘情況為兩端平方的較小值。$U_{\max}$ 為兩端平方的較大值。故

$$
1+U_{\min}\le1+t^2\le1+U_{\max}.
$$

分子區間分別為

$$
1-t^2\in[1-U_{\max},1-U_{\min}],\qquad
2t\in[2(t_0-r),2(t_0+r)].
$$

由分母區間嚴格正，對每個分子上下端點與分母上下端點求所有四個有理商，再取最小與最大，就能取得 $c(t)$ 和 $s(t)$ 的**保守精確有理包絡**。這是 sound 的區間擴張，但並非必然最緊。遇到跨零或其他依賴膨脹時，只能失去可證明性，不能憑近似偷渡 `PASS`。

W5 將 $R(t)$ 對每個頂點的兩個座標做有理區間算術，另加一組**固定**的平移 $\tau$，對侵蝕半平面計算全區間上界。若所有上界均不大於零，則

$$
\forall t\in I,\qquad R(t)Q+\tau\subseteq K\ominus B_\infty(\varepsilon).
$$

上式比每條量化折線「存在某個合法旋轉角度」更強；取區間中心的角度即可得到存在性的直接見證。有限個被證過的胞**不等於**對 $SO(2)$ 全部角度的分割，也不需要覆蓋所有角度才能為每條字典路徑找到合法放置。

## 5. 證書職責分離

W5 發行的 JSON 區分以下證據層：

| 欄位 | 可承擔的責任 | 不可推論之事 |
|---|---|---|
| `dictionary` | W3 獨立字典與預算是否窮盡 | 所有角度／所有曲線自動成立 |
| `trig_enclosures` | 半角區間每個 $t$ 的 $c,s$ 安全有理上下界 | 最緊三角函數界或全部 $SO(2)$ |
| `placements` | 所選區間、固定平移、全部侵蝕半平面上界 | 任意未列區間也可放置 |
| `m1_midpoint_witnesses` | AGPM-M1 精確代表頂點滿足侵蝕半平面 | 整個角度胞由 M1 單獨證明 |
| `outcome` | 有限字典三態驗收 | 最小覆蓋面積／原猜想最優性 |

`moser_w5_checker.py` 不匯入 W5 Producer/Core，會透過 W3 獨立檢查器重新枚舉字典並重算所有角度包絡、平移及上界，同時另行調用既有 AGPM-M1 獨立規則檢查器。Python 核查器仍是需要人類數學審核的可信基底候選，**不是 Lean／Coq 定理證明**。

## 6. 四個對抗性示範

1. `complete_se2_rational_octagon`：8 邊、面積 $2145/512$，$n=2,q=1/4$，完整枚舉 1,089 路徑；使用中心 $t=0,1,-3/4,3/4$、半徑 $r=1/2048$ 的四個正寬度胞，全部為 `SE(2)`；需 79 份去重的 M1 代表頂點見證。
2. `partial_40_se2_octagon`：相同容器但只核對前 40 條，必須輸出 `NOT_EXHAUSTED`。
3. `thin_octagon_catalog_gap`：面積 $1151/512$ 的狹窄八邊形，有部分曲線無法在有限胞目錄找到證書；輸出 `FINITE_ANGLE_CATALOG_INSUFFICIENT`，**不是**曲線不存在任何其他放置、也不是 Moser 反例。
4. `full_reflective_e2_octagon`：面積 $8711/2048$ 的八邊形，使用一個反射胞完成該字典；此收據只能標 `E(2)`，不得冒充保方向的 `SE(2)`。

上述面積均以有理鞋帶公式精確計算。這些容器面積遠大於 Moser 既有幾何上界，僅用於驗證 AGPM 從長方形切換到一般凸多邊形的精確證書工作流程。

## 7. 可重播與信任邊界

原始碼只能使用 `Fraction` 及標準函式庫，拒絕 JSON 浮點數、非正規有理數、非凸容器、零寬度角度、目錄重複、非法反射、錯誤的量詞與曲線型別。與 W0–W4 相同，`UNKNOWN`／受限目錄失敗不可提升為不存在證明。

```powershell
$env:PYTHONPATH="src"
python -B scripts/validate_moser_w5_source.py
python -B -m unittest discover -s tests -p "test_moser_agpm_w5_*.py" -v
python -B scripts/run_agpm_moser_w5.py
python -B scripts/verify_agpm_moser_w5.py
```

完整 Windows 原生驗收用 `scripts/run_moser_w5_windows_validation.ps1`，會連同 W0–W4 回歸測試重播。安裝 delta 只允許新增檔案，不能覆寫 AGPM 正典或 RH 分支。SHA-256 是位元完整性收據，不等同邏輯正確性的證明。

## 8. 本輪結論與禁止外推

W5 已可在指定受限運算域中，對**無限多個實數角度值**逐點證明指定網格折線的凸多邊形包含性，並由獨立檢查器再算一次。其一切普遍曲線結論均明示依賴第 2 節的解析逼近引理與完整有限字典重播。

本結果不是更小的 Moser 競爭性上界、不是最優性證明，也不是無條件驗證所有 Moser 變體；允許反射和只允許保方向運動的問題版本仍需分清。接下來若要有數學前沿價值，必須把證書域逐步收緊到真正有競爭力的容器，並將失敗案例轉化為可證或可駁的幾何責任，而不是單純增加例子。
