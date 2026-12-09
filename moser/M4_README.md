# AGPM M0–M4 — 完全離線跨表示幾何證書整合包

**日期：** 2026-11-11  
**適用：** Windows Python 3.10+（請在本機 Python 3.14 重播）；Linux/macOS Python 3.10+  
**基線：** `kakon77777-commits/AGPM` 私人倉庫 `feat/agpm-m3-microcell-intersections`  
**M4 建議新分支：** `feat/agpm-m4-joint-constraint-proofs`  
**研究邊界：** NO RH/GRH claims, no theorem-prover formalization, no GitHub Actions or required network.

本包完整包含已通過先前本地驗收的 M0、M1、M2、M3 參照套件以及這一輪新增的 M4。所有新功能位於 `src/eml_t2a/agpm/m4_joint.py` 和 `m4_checker.py`。**不要改動既有 M0/M1/M2/M3 的模組，亦不要覆蓋 `main`。**

## 快速驗證

在解壓後資料夾執行：

```bat
run_windows_local.bat
```

或跨平台：

```sh
sh run_posix_local.sh
```

如需先檢查 ZIP 內容：

```bat
python scripts\verify_sha256_manifest.py
```

然後執行所有單元測試、重播及獨立 checker。所有步驟只需 Python 標準函式庫。

## 新增 M4 的意義

M4 研究同一來源實數平面中的目標聯合集合：格子、M1 受限公式條件與 M3 多中心微觀 π 環胞的共同交集。支援：

- 原公式排除、全微胞空交、格—微胞排除；
- AND 必要 Band 條件縮域；
- 有理切點半開格精確二分，合成不同原因的局部排除；
- M1+M3 在同一來源有理點上的可重核見證；
- 全格 M1 包含與全微胞包含的合成證書；
- `UNKNOWN` 留存與來源驗證；
- 外環／內環間的符號式 H 映像，**不計算目標超越座標，也不捏造原生內環微胞號**。

正式數學命題、前提、失敗案例及規則：[`docs/agpm/AGPM_M4_EXECUTABLE_CONTRACT.md`](docs/agpm/AGPM_M4_EXECUTABLE_CONTRACT.md)。本環境測試與仍須進行的 Windows 整合驗收：[`docs/agpm/AGPM_M4_VALIDATION_REPORT.md`](docs/agpm/AGPM_M4_VALIDATION_REPORT.md)。

## 私人 GitHub 整合建議

由目前最新的 `feat/agpm-m3-microcell-intersections` 分支派生 `feat/agpm-m4-joint-constraint-proofs`；將本包新增的 M4 程式碼、測試、契約、證據及更新後腳本整合，保留本地已有的 `paper/` 12 篇論文及其餘上游資料。不要直接將 ZIP 覆蓋整個 checkout；此包只有既有 M0～M4 工程 subset，不含完整 `paper/` 等 Git checkout 內容。

GitHub 遠端未由本輪更改。若要推播，請在你的本地 Windows 代理完成對照、執行測試、檢查 git diff 後自行提交／推播。使用本地 Python，不需要 GitHub Actions。

## 科學聲明

本包的 `EMPTY_PROVED`、`FULL_PROVED`、`WITNESS_PROVED` 僅對受限來源域及 checker 規則具有有限規格下的證書意義；`UNKNOWN` 不表示真或假。沒有零點矩陣、沒有 RH／GRH 的證明、沒有未證猜想的資料輸入。數學上較廣的同胚引理仍只有紙面驗證，尚無機械形式證明。
