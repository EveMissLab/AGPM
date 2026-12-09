# AGPM-M10｜離線增量整合說明

本包中的 `M10_DELTA_ONLY/` 僅含新增 M10 檔案；你在 Windows 端已有獨立驗收的 M9 本地分支。**請勿把 `FULL_REFERENCE_M0_M10/` 整棵複製覆蓋到私人 Git 倉庫**；它只供離線重播與測試比較。

本增量設計不修改 `main`、`paper/`、M0～M9 既有程式碼、既有重播 JSON 或舊批次腳本。ZIP 建立過程不使用 GitHub Actions，不進行任何遠端 Git 寫入。

## Windows 本地代理操作

從已驗收的本地 M9 分支派生：

`feat/agpm-m10-multifiber-quantifier-plans`

把 `M10_DELTA_ONLY/` 的內容按相對路徑**新增**到原始 AGPM 工作樹；如果任何目標檔案已存在，請先人工核對差異，而非盲目覆蓋。不要推送或更新 `main`。在專案根目錄執行：

```bat
python scripts\verify_agpm_m10_delta_manifest.py
run_m10_windows_local.bat
```

必須確認：M0～M10 單元測試全部通過；M10 產生與獨立驗證器對同一批收據一致；重播後再次 SHA-256 驗證通過；原有 M0～M9 的證據位元組與正典 `paper/` 皆未改動。

Linux/macOS 可用 `sh run_m10_posix_local.sh`，無須仰賴解壓工具是否保留 executable bit。

如果還要量測成本（僅為額外研究，不改動固定證據），可選擇：

```bat
python scripts\profile_agpm_m10.py 11
```

## M10 範圍

- 有界半開實數纖維數：2～4；來源軸：2～4；最高共 8 軸。
- 算法：有理仿射合取、嚴格與非嚴格端點、同質量詞塊內有限排列、完整成本帳本。
- 來源幾何：維持 M5／M9 受限微觀 π 環接口，不改 TCGCT／TCGQT 正式定義。
- 觀測輸出：`PROJECT`、`ALL_BASE`、`NO_BASE`、`SOURCE_POINT`、全存在量詞的 `EXPLICIT_TUPLE` 或 `UNKNOWN`。
- 尚未實現：一般非線性實數量詞消去、完整證明器、Lean／Coq 全形式驗證、RH／GRH 證明。

## 封包內容

- `M10_DELTA_ONLY/`：只含本版新增原始程式、測試、獨立 Checker、腳本、正式 UTF-8 Markdown 技術契約、重播證據及 SHA-256 清單。
- `FULL_REFERENCE_M0_M10/`：供隔離重播用的參考樹，**不要覆蓋本地已驗證倉庫**。
- `README.md`：這份封包的最外層說明。

核對與測試結果見 `docs/agpm/AGPM_M10_VALIDATION_REPORT.md`；執行合約見 `docs/agpm/AGPM_M10_EXECUTABLE_CONTRACT.md`。
