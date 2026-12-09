# AGPM–Moser W19｜本地整合與 Windows 驗收

**父版本**：W18 `90aced9c71914817b7351371acfb03312d590c5c`（已完成 Windows 1,410 項驗收）  
**新分支建議**：`feat/agpm-moser-w19-proof-bottleneck-atlas`  
**狀態**：受限 W15 原始選角資料與 W18 已認證來源下的條件性圖譜；不聲稱新面積、世界紀錄或最優證明。  
**原始數學正典**：`docs/agpm/AGPM_MOSER_W19_FORMAL_SOURCE_2026-11-18.md`。

W19 只新增文件、原始碼、資料和腳本。沒有改動 W0–W18、AGPM M13–M25、RH、BSD 或 `main` 的任何已驗收檔案；亦不會自動合併或推送 GitHub。

## 正式安裝

先確認原本已驗收的 W18 工作樹乾淨。由 W18 提交建立**新的本地分支**，並在 AGPM 倉庫外解壓本 ZIP。在解壓根目錄執行：

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

不得將 M13–M25 ZIP 或其他未追蹤研究封包加進 W19 commit。

## 完整 Windows Python 3.14.5 驗收

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w19_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

驗收順序：正式 UTF-8 來源檢查、M1/W19 imports、W15 原始 677 條放置與角度來源核對、W16/W17/W18 父證書與 Git 祖先、W19 收據產生、W0–W18 歷史測試、W19 新測試、W19 獨立收據重播。

- `-Quick`：保留**完整原生父證書閘**，但略過 W0–W18 的全部單元回歸；不可把 Quick 當成 FullHistory。
- W0–W18 歷史測試已驗收的基準數為 **1,410**；W19 新增測試數以解壓後實際執行結果為準。
- Windows Git SHA、真正測試數、收據 SHA-256 與退出碼應由本地腳本輸出，不可從 Linux 預驗收推定 Windows 已通過。

## 證書界線

W19 的獨立 Checker 不匯入 W19 Producer/Core，重算 32 個局部上界、上一格負值反例、原始 W16 全部來源索引、每條 W15 選角的完整性、路徑支撐面餘量與精化排序。但 Standalone 接受的 W15 選角表只是**有釘選摘要的資料**，不是原始放置已經在此證書內重播的宣稱。真正原始 W15/W16/W17/W18 父閘由 `w19_parent_gate.py` 對本地 Git 原始資料另行核查。

精化方案是研究排程建議，不是已被證明存在的新 SE(2) 放置。面積與共同凸容器維持 W18 不變。原始 W3 曲線逼近引理也仍未在 Lean／Coq 中全部機械化。
