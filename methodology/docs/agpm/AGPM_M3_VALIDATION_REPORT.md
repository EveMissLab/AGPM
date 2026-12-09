# AGPM-M3 離線測試與證明邊界驗收紀錄

**日期**：2026-11-11  
**原始碼**：`AGPM_M3_Offline_Validated_2026-11-11.zip`  
**測試環境**：本次在容器內以 Linux／Python 3.13.5 執行（**非**使用者 Windows Python 3.14 真機）  
**依賴**：Python 3.10+ 標準函式庫（`fractions.Fraction`、`unittest`、`json` 等），無網路，無 GitHub Actions。

## 一、程序驗收

執行：

```bash
python3 -m unittest discover -s tests -p 'test_agpm_m*.py' -v
python3 scripts/run_agpm_m0.py
python3 scripts/run_agpm_m1.py
python3 scripts/verify_agpm_m1_bundle.py
python3 scripts/run_agpm_m2.py
python3 scripts/verify_agpm_m2_bundle.py
python3 scripts/run_agpm_m3.py
python3 scripts/verify_agpm_m3_bundle.py
```

本次結果：**總計 95 個 `unittest` 方法通過**（M0=10、M1=18、M2=32、M3=35），M1=12、M2=15、M3=23 筆參照記錄皆通過各自獨立檢查器。M3 的 35 個測試方法包含固定種子 180 筆額外輸入，但不以這些有限樣本取代任意全域數學證明。

驗證範圍涵蓋以下新案例：

- 半開徑向胞、四條半軸以及 L1 方向分界；
- 有理內外 π 界不足時不強判；
- 中心點作獨立 `CENTER_POINT`，不可分配虛假的微環方向；
- 同心徑向／方位不交、異心遠距離、嵌入半徑差；
- **三個來源 π 圓盤兩兩非空、三重交域卻為空**之精確權重證書；
- 嘗試篡改證書主張、圓心、來源點、環號、角向索引、權重、規則名稱、內環微胞、外圓新增邊界、來源字串與多餘欄位時須拒絕。

## 二、證據層級與未完成項目

| 項目 | 本輪結果 | 不能推論 |
|---|---|---|
| M3 受限規則檢查 | 35/35 本環境測試通過 | 不是所有平面集合的完備決定器 |
| 全套 M0–M3 回歸 | 95/95 本環境測試通過 | 不是完整 AGPM 遠端倉庫的所有功能保證 |
| 來源證書 replay | M3 23/23 檢查通過 | 證書檢查器尚未經 Lean／Coq 驗證 |
| π 數值界 | 沿用可信 M0 有理包絡 | 不支援任意代數角精確等角分區 |
| 外環到內環 | 繼續以 M2 符號式 H 像表示 | 不宣稱內環原生微胞索引已被驗證 |
| 使用者 Windows Python 3.14 | `NOT_RUN_HERE` | 需當地代理覆核 |
| 私人 GitHub 分支整合／推播 | `NOT_PERFORMED` | `main` 未修改 |
| 黎曼猜想／GRH 應用 | `NOT_PERFORMED` | 無零點資料、無猜想證明 |

## 三、仍需本地端驗收

1. 解壓 ZIP 至全新資料夾，執行 `run_windows_local.bat`，保留完整退出碼與標準輸出。
2. 從 `feat/agpm-m2-symbolic-bridge` 派生 `feat/agpm-m3-microcell-intersections`；只加入 M3 新增文件。
3. 在原 Git checkout 重做 M0–M3 回歸及各證書重播，核對是否有不在本 ZIP 中的其他模組／測試依賴。
4. 不啟用 Actions；不要為了跑這個驗證而修改 `main` 或將研究文稿放進程式測試來源。
5. 若有衝突，保留失敗收據，回報 python trace、git diff 和版本，勿將未知或錯誤證書硬標成通過。

## 四、檔案完整性

`SHA256_MANIFEST.json` 記錄各檔案二進位雜湊，只用於交付版本比對，不作作者身份簽章、可信計算證書或數學結論依據。
