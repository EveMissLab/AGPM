# AGPM × Moser W17｜Directional Source-Tube Certificates

**版本與日期：** W17／2026-11-18。**父基準：** `e0037d5813285ec48d8a7848bd0d2bd17a0c6512`（已通過 Windows 的 W16）。

## 新增的證明能力

W15 以 `1/2 * L1(normal)` 為所有來源曲線的投影誤差。W17 將弦線插值與量化誤差分離，為每個支撐法向建立精確有理平方上界：`(1/4 + sqrt(2)/8) * L2(normal)`。W17 驗證逐面可節省的餘量，再從 W15 凸八邊形嚴格收縮相同數值。**沿用 W15 的 677 條 SE(2) 曲線放置見證，沒有改變它們的角度與平移函數。**

完整條件性證書的新面積為 `32137833170313494029941386192311/10727884622640191943313887068160`，約 `2.9957288226692538`；父容器面積約 `3.6649923418789307`。面積改善不是 Moser 最優性證明，也不具競爭性。完整論證在 `docs/agpm/AGPM_MOSER_W17_FORMAL_SOURCE_2026-11-18.md`。

## 證據型別

`verify_agpm_moser_w17.py` 只接受 **條件性幾何轉移證書**：它獨立重驗 W16 的 412 條排除與 677 條閉合方格來源見證、8 條支撐面的有理平方界、全頂點與八邊形面積；**不取代 W15 原始放置重播**。

Windows 完整驗收腳本另先執行 `w17_parent_gate.py`，重新驗證原始 W15 父鏈、W16 來源證書及 W16 Git 祖先關係。這一道檢查不可跳過。`-Quick` 可略過 W0–W16 回歸測試，**不能**略過父證書閘。

## Windows 安裝

先將父 W16 的增量與收據提交並使工作樹乾淨。從 W16 提交建立新本地分支：

`feat/agpm-moser-w17-directional-mesh-tubes`

解壓本 ZIP；在解壓根目錄執行：

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w17_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

只新增 14 個檔案；額外生成 `evidence/AGPM_MOSER_W17_REFERENCE_REPLAY.json`。驗收成功後依既有約定由本地端提交 15 個檔案並推送；M13–M24、RH、BSD、`main` 不動。父版本證書和 SHA 不一致時拒絕安裝。

## 未完成與明確限制

- Linux 的 W17 自身驗證不冒稱已在 Windows 3.14.5 重播 W15 原始證書。
- W3 的解析曲線逼近引理仍未連同整套 Python 實作在 Lean／Coq 中機械化。
- W16 的 160 條邊界見證只屬閉合集合值量化模型；不能直接聲稱適用每一種確定性 tie-break。
- W17 不是新的 Moser 最優解、不是新的競爭性面積界限，也不是通用 CAD。
