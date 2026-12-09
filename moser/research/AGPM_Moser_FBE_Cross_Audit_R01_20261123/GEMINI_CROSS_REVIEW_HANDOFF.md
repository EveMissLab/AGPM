# Gemini 交互審查任務書｜AGPM–Moser FBE Cross-Audit R01

**請直接挑戰這個證書，不要因為它來自 GPT 就優先相信。**

## 固定來源

- Repo：`https://github.com/kakon77777-commits/AGPM`
- FBE-R00 鎖定 commit：`52e685637cc859ca5f9f4efd7ba26aca8807b7d4`
- 來源證據：`evidence/AGPM_MOSER_FBE_R00_REFERENCE_REPLAY.json` 的 `certificate.exact_rationalized_snapshot`
- 來源實作：`src/eml_t2a/agpm/moser_fbe_r00_engine.py` 的 `_exact_rational_snapshot`
- GPT 研究：`AGPM_Moser_FBE_Cross_Audit_R01_20261123.md`
- 原始碼與資料：`code/independent_checker.py`、`data/candidate_adversarial_unit_worm.json`、`data/all_se2_unsat_certificate.json`

## 交互審查的五項任務

1. **獨立逆向建立幾何資料：** 不匯入 GPT 的證書產生器，直接重讀 GitHub FBE-R00 來源 JSON，驗證 11 點凸包及精確面積 $50485813/200000000$ 與本封包完全吻合。
2. **獨立驗證四段單位曲線：** 精確段長 $9/20,1/6,1/24,41/120$；轉角 Cayley 半角參數 $1,1/4,1/8$。驗證每段方向單位長、總曲線長度恰 1、頂點正確。
3. **從零驗證全部姿態：** 對鏡射正負與旋轉半圈正負的四張圖表，重建 27 個 Farkas 三面抵銷證書；不要使用現成 checker 的函式。請特別檢查 Cayley 半圈邊界、outward normal 符號、二次多項式在 dyadic 閉區間上的正性。
4. **證書安全邊界：** 對所有允許平移旋轉與鏡射，檢驗無法放入 $K_{\mathrm{snap}}+(1/3000)B$。對照 source 的 `round(float(x)*10000)`，確認原數值 K_eq 是否在此厚化內。若找出一個具體合法放置，立即提出分數或區間反證推翻本包。
5. **修正 FBE 後繼研究：** 若上述證書有效，將曲線 `CrossAudit4_9_20` 加入 FBE-R01 對抗池，進行零形狀先驗的重新平衡。分清楚：新形狀數值最佳化、有限池精確可行、對全部曲線普適、全域最優、等號剛性。不能由其中一層跳到下一層。

## 必須遵守的判準

- 不能只用離散 36／48／1,440 個角度掃描報告 SAT 或 UNSAT。
- 任何「全 $SE(2)$ 不可放置」需完整覆蓋旋轉參數，加上平移消元或獨立 CAD/Farkas 計算。
- 原始 `FBE-R00` 明確保留 `all_W1_universality_proved=False`；本輪反例不應被當成對既有證明的推翻，而是對原候選幾何的精確改進義務。
- 不可宣稱本包證明一般 Moser 蟲問題的最優形狀。
- 若新的自由邊界候選仍有逃逸蟲，必須保存數值候選、精確反例、邊界等號與使用的曲線族。

## 建議回傳結構

`INDEPENDENT_REVIEW.md`、`CERTIFICATE_RECHECK.json`、`COUNTEREXAMPLE_OR_ACCEPTANCE.json`、`FBE_R01_NEW_CANDIDATE.json`（若有）、測試程式與 manifest。若無法確認某項，請標 `OPEN`，而不是標 `PASS`。

## 最小指令

```powershell
python .\code\independent_checker.py
python -m unittest discover -s tests -p "test_*.py" -v
```

以上是 GPT 提供的參考驗證；**真正的交互審查應由 Gemini 另寫一套從 GitHub 原始證據起算的獨立檢查器。**
