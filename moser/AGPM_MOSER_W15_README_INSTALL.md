# AGPM × Moser W15 — 三取樣點聯合二次排除與完整有限網格證書

**日期：** 2026-11-16  
**父分支：** `feat/agpm-moser-w14-lipschitz-liftability`，Windows 已驗收提交 `b1393d1de8872f016adeb2f25008b0d2aee58928`  
**新分支建議：** `feat/agpm-moser-w15-joint-sample-quadratic-dual`  
**安裝規則：** 只新增，不覆寫，不連網，不自動提交／推送。AGPM 正典、通用 M13–M21、RH、BSD 與 `main` 不修改。

## 本輪證書能力

W14 已以兩兩量化方格距離排除 364 條不可能由 $1$-Lipschitz 原始曲線量化而來的路徑。W15 新增了**共用中間取樣點**的精確有理二次必要條件，額外證明 48 條不可能存在同一來源，留下 677 條尚未被排除的路徑。對這 677 條以 W14 已釘選的 SE(2) Cayley 角度胞、精確分段平移與三次 Bernstein 全區間核查，成功證明固定八邊形的共同支撐值可內移至 `2190/65536`。

- W14 面積：`1046316511577887729223579/284191889832819619266560`
- W15 面積：`103114548886277081952852569/28134997093449142307389440`
- 數學地位：確切必要性排除 + 完整指定有限字典放置；**並非**原始來源完整可實現性判定、最優 Moser 證明或競爭性面積界限。
- 正典數學論文：`docs/agpm/AGPM_MOSER_W15_FORMAL_SOURCE_2026-11-16.md`（原始 UTF-8 Markdown）。
- 依賴 W3 解析逼近橋接；尚未完成 Lean／Coq。原生 AGPM M15–M21 CAD 並未合併或冒充交叉核查。

## 安裝

先在本地將乾淨且已提交的 W14 分支固定後，建立一條**獨立 W15 分支**，不要從 RH 或通用 AGPM M21 分支建立：

```powershell
cd '<WORKSPACE>\AGPM'
git status --short
git switch feat/agpm-moser-w14-lipschitz-liftability
git switch -c feat/agpm-moser-w15-joint-sample-quadratic-dual
```

從本 ZIP 解壓資料夾執行：

```powershell
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM'
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM' --apply
```

`install_delta.py` 必須先確認 W14 正式重播收據與主證書 SHA、全部增量檔 SHA-256、無覆寫和安全路徑，才允許新增檔案。要重新安裝同份封包時必須拒絕覆寫。

## Windows 3.14.5 完整驗收

```powershell
powershell -ExecutionPolicy Bypass -File '<WORKSPACE>\AGPM\scripts\run_moser_w15_windows_validation.ps1' -RepoRoot '<WORKSPACE>\AGPM'
```

`-Quick` 只執行來源、父收據、W15 新增測試與收據重播，略過 W0–W14 全歷史回歸；**不能**把 Quick 說成全歷史驗收。

正常完整驗收：W0–W14 的 1,075 項 + W15 新增 57 項，預期合計 **1,132 項**。以實際 Windows stdout/stderr、退出碼與兩份收據 SHA 為準；Linux 預驗收不代替 Windows 完整驗收。

驗收成功後，可以按照已約定的本地代理流程，**只提交新增 W15 的 14 個增量檔案及第 15 個新生成的 `AGPM_MOSER_W15_REFERENCE_REPLAY.json`**。保留其它 M13–M21 ZIP，勿用 `git add -A` 混入。

## 研究與驗證分層

- W14 主證書是必要的獨立已驗證父來源；不以 hash 本身代替數學核查。
- W15 Producer 的二次極小化採有限候選點；W15 Checker 採**三段二次式**重新求最小值。
- W15 Checker 不匯入 W15 Producer 或 Core，且全部 677 條重新核對整段角度胞的三次 Bernstein 證書。
- `UNKNOWN`、前綴未窮盡及固定表示失敗，均不能提升為幾何不存在性或 Moser 最優性證明。
