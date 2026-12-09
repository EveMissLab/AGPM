# AGPM–M13｜全域幾何證書網關：跨域語義保真與無界線性全域證書

**定位：** AGPM 主線的新增幾何證書型別，不是 RH–AGPM R21，也不與 BSD × RH–AGPM 交叉研究混合。

**本輪已做到**：

- 實數有理仿射多面體上的無界全域 `GLOBAL_DISJOINT`、`GLOBAL_INCLUDED` 與有理來源點 `GLOBAL_WITNESS`，使用標準 Farkas 非負乘數。
- 可組合的有理線性幾何映射，並直接在原始來源變數上驗算拉回不等式。
- 對明示有限來源集合的精確枚舉、像集全包含／來源全包含區分、非單射資訊損失判定。
- 不匯入產生器的獨立 Checker、負面篡改測試、SHA-256 發行清單、Windows 本地 M12 原始來源核對腳本。

**沒有做到**：普遍數學命題自動定理證明、任意幾何域完整決定性、形式驗證內核、RH/GRH/BSD 證明、非線性與超越函數通用證書。

## 離線預驗收

在封包根目錄：

```powershell
powershell -ExecutionPolicy Bypass -File .\M13_DELTA_ONLY\scripts\run_local_validation.ps1
```

## Windows 本地 M12 來源整合驗收

請先從 AGPM-M12 已驗收分支建立**新的本地 M13 分支**（建議 `feat/agpm-m13-geometric-proof-gateway`），不要從 RH R20 分支直接新增 AGPM-M13。新分支建立前先檢查本地工作樹 clean；不要把額外的 W0 Moser 本地分支覆蓋掉。

```powershell
powershell -ExecutionPolicy Bypass -File .\M13_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM'
```

`-RepoRoot` 只讀核對 M12 父提交祖先關係及三份來源檔 SHA-256，不寫入原工作樹。若來源不同即 fail closed。資料夾 `M13_DELTA_ONLY/` 是**唯一增量檔案集合**；整包可置於原倉外驗收，再由本地代理選擇追加整合。

正式論文：`M13_DELTA_ONLY/paper/AGPM_M13_全域幾何證書網關_正式UTF8.md`。域矩陣：`M13_DELTA_ONLY/docs/GEOMETRIC_DOMAIN_INVENTORY.md`。
