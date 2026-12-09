# AGPM-M4 離線驗證報告

**日期**：2026-11-11  
**狀態**：本環境參照驗證已完成；Windows Python 3.14 與原私人 Git checkout 整合待使用者本地驗收。  
**保留限制**：所有驗證為有限工程測試；不等於 Lean/Coq 機械形式證明，不涉及 RH/GRH 真假。

## 驗證範圍

- 舊版 M0～M3 必須全部重跑，不容因加入 M4 破壞先前 95 個測試。
- M4 新增 47 項單元測試；另有固定重播案例 26 筆。
- 至少涵蓋來源公式與微觀環各自非空而聯合域為空的案例：`02_affine_mixed_split_empty`。
- `03_affine_without_split_unknown` 必須維持 UNKNOWN，確定二分並非只是顯示操作。
- `01_band_narrow_micro_empty` 應直接採取 AND 必要 Band 縮域，不強制分割。
- 同一來源點見證應分別通過 M1 與 M3 的獨立 checker；兩份收據替換或篡改後必須拒絕。
- `FULL_PROVED` 不得將包含中心的微環胞無條件當成全格包含。
- 對 L1 投影方向、半開端點、π 包絡不足、外圓周新增邊界、目標原生微胞編號保留失真限制。

## 本環境已完成的實測（2026-11-11）

| 項目 | 結果 |
|---|---|
| M0–M3 原有測試 | 95／95 PASS |
| M4 新增單元測試 | 47／47 PASS |
| M0–M4 總單元測試 | **142／142 PASS** |
| M4 固定證書重播 | **26／26 checker accepted**（其中 `UNRESOLVED_ONLY` 不構成定理） |
| 有限隨機微胞格檢查 | 220 組有理格與微胞；每組 5 個有理來源點，共 1,100 點作矛盾檢查 |
| M4 產生器與 checker 隔離測試 | PASS；關閉 M4 產生器局部判準後，原證書仍可由 M4 checker 檢查 |
| 本環境 Python | 3.13.5 |
| 網路與 GitHub Actions | 未使用 |

**解讀**：新版本在受限語法及已選取的有限測試下，尚未觀測到與原 M0–M3 產生衝突的結果。此數字不是全域可靠性定理；仍須審查推理規則本身與來源函式庫。

## 規則依賴

目前獨立 M4 checker 不引用 M4 產生器，但依賴 M0 Machin π 有理包絡的數學正確性，以及 M1／M3 既有獨立 checker 的可靠性。其算術重算檢查的是具體 certificate；並未執行 formal kernel 检證。不存在共同盲點的保證需更外部的驗證方法。

## 本地重播命令

```bat
python scripts\verify_sha256_manifest.py
run_windows_local.bat
```

全套批次分別呼叫 `unittest discover`、M0～M4 參照生成、M1～M4 receipt checker。若中途失敗就非零退出。重播後 evidence 檔案內容預期與本包版本一致；若本地 Python 將換行改寫，先在**新解壓資料夾且未重播前**核對 SHA-256。

## 明確待驗

- [ ] Windows 10/11 + Python 3.14 真機執行整體套件。
- [ ] 和使用者私人 AGPM M3 最新分支逐檔比對並整合。
- [ ] 完整 Git checkout 的相依與目錄、`paper/` 留存核對。
- [ ] 任何後續依 Lean/Coq 形式化的個別證明義務。
- [ ] 與現有數學判定器的公平效能對照（本輪未進行）。

## 驗收聲明

僅當本地代理提供實際 `unittest`、M4 重播 checker、Git diff 與 Commit 的可核對紀錄後，才能將「使用者 Windows／遠端分支已驗收」改為 `YES`。本報告不預先代替使用者聲稱遠端變更成功。
