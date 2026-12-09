# AGPM-M2 2026-11-11 離線驗證報告

**套件**：`AGPM_T2A_M2_Offline_2026-11-11`  
**預期 Python**：3.10+，僅標準函式庫  
**驗證性質**：有限參考實作、來源規則重算與外內環符號搬運契約；非 Lean 機械證明。

## 驗證範圍

- 繼承 M0 及 M1 原碼／單元測試，確認新增 M2 未使既有測試回歸。
- M2 產生 15 組固定可重播案例，涵蓋來源全胞包含、排除、存在見證與未知。
- 對每筆 M2 證書，M2 檢查器重建原始格網，核對 M1 源公式與半開格，呼叫 M1 獨立規則檢查器重新推導，再核對符號搬運狀態。
- 反篡改測試包含源環號、格號、中心、半開邊界、π 包絡、見證、目標微環地址、目標外圓邊界、映射種類等。

## 預期核對指令

```bash
python -m unittest discover -s tests -p 'test_agpm_m*.py' -v
python scripts/run_agpm_m0.py
python scripts/run_agpm_m1.py
python scripts/verify_agpm_m1_bundle.py
python scripts/run_agpm_m2.py
python scripts/verify_agpm_m2_bundle.py
```

M2 承接 M1 已有定理及驗證器，**「M2 獨立」指檢查器不直接採信 M2 生產者的聲稱；不表示與 M1 的程式、數學依賴完全隔離**。

## 本環境已完成的實測結果

- 執行環境：容器內 Python 3.13，POSIX 離線執行。
- M0：既有測試保留，`run_agpm_m0.py` 證據生成成功。
- M1：既有 12 筆重播案例由 M1 獨立規則檢查器接受；`UNKNOWN` 僅表示未決。
- M2：15／15 筆來源證書與符號搬運證書經 M2 checker 接受（其中包含未決案例）。
- M0 + M1 + M2：總計 **60／60 項單元測試通過**（M0 10、M1 18、M2 32）。
- 正式聲稱範圍：有限參考程式測試通過；沒有執行 Lean 等形式證明器，沒有進行實機性能比較。

## 仍未驗證

- 使用者 Windows 10/11 + Python 3.14 實機執行。
- 在實際遠端 `kakon77777-commits/AGPM` 的完整工作樹上整合與版本衝突檢查。
- AGPM 論文系列的跨篇獨立數學審計、Lean／Coq／Isabelle 驗證。
- 真實 RH／GRH 零點資料、任意維多對一投影證書與性能加速。

若使用者端失敗，請回傳命令、exit code、完整 traceback、Python 版本、提交哈希和本地修改列表；不用啟用 GitHub Actions。
