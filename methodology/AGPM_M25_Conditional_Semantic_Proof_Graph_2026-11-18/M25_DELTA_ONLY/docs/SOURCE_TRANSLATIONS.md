# AGPM–M25｜來源語義橋接契約

## 1. M15 到 M22

令 $I=[a,b]$ 且 $a<b$，新增 $J=[0,1)$。對每個 M15 多項式 $p_i(x)$，建立 M22 多項式 $P_i(x,y)=p_i(x)$，保持原子關係、布林公式及量詞。

對任何來源公式 $\phi(x)$，由於 $J$ 非空：

$$
(\exists x\in I\;\phi(x))\iff(\exists(x,y)\in I\times J\;\phi(x)).
$$

$$
(\forall x\in I\;\phi(x))\iff(\forall(x,y)\in I\times J\;\phi(x)).
$$

此處第二個等價式只因為 $\phi$ 與 $y$ 無關且 $J$ 非空才成立，絕不允許將任意 $\forall x\exists y$ 偷換成 $\exists x\forall y$。

## 2. M13 到 M15

僅接受實一維封閉非空區間與一至三個仿射非嚴格原子所形成的有序合取。M13 source constraints 為 $-x\le-a$、$x\le b$，projection 為恆等映射。每個 $c+ux\le0$ 翻譯為 $ux\le-c$，每個 $c+ux\ge0$ 翻譯為 $-ux\le c$。M13 的 `GLOBAL_WITNESS` 與 `GLOBAL_DISJOINT` 分別建立 M15 存在真與存在假。只接受原 checker 驗收之 Farkas 有理乘數或原始來源見證。

## 3. 原版 M24 重播

M25 `M24_NATIVE` 僅投影已驗收的 `M24_CROSS_VERIFIED_EXISTENTIAL` 為精確 M22 source SHA 上的 signed EXISTS fact。原版 M24 checker 會自行重播 M22、M23 native receipt 和 M22↔M23 的有界閉 x／半開 y 語義嵌入。不允許只見相同 SHA 就宣稱相同來源語義。
