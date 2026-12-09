# M23｜證明責任與剩餘缺口帳本

| ID | 證明責任 | 本輪狀態 | 驗證方法 |
|---|---|---|---|
| M23-P01 | 符號分層互斥且完備 | `PAPER_PROVED_AND_CHECKED` | 每一纖維係數列舉 `-/0/+`，Checker 從來源重建 |
| M23-P02 | 嚴格／非嚴格界的精確 FM 比較 | `PAPER_PROVED_AND_CHECKED` | 正分母交叉乘積、兩端點正確性、隨機有理比較 |
| M23-P03 | 基底多項式 Bernstein 有理包絡 | `PAPER_PROVED_AND_TESTED` | 張量基底凸性與係數精確重算 |
| M23-P04 | 所有網格胞完整覆蓋原始 B | `CHECKED` | 每軸端點及全笛卡兒積重新列舉 |
| M23-P05 | 每個胞的真分支／所有假分支 | `CHECKED` | 獨立 Checker 的每胞每分支核對 |
| M23-P06 | 回譯至原始來源語義 | `PAPER_PROVED_AND_CHECKED` | PROJECT/INCLUDED/DISJOINT/來源見證嚴格型別 |
| M23-P07 | M22 原始程式與歷史繼承 | `MODEL_M22_REPLAY_PASS; WINDOWS_PENDING` | 11 筆 SHA、Git 祖先、M22 原版 FullHistory |
| M23-P08 | 一般多維 CAD 完備性 | `NOT_CLAIMED` | 本輪只消去一個線性實纖維 |
| M23-P09 | 基底一般非負多項式的判定完備性 | `OPEN` | Bernstein 包絡只有充分性 |
| M23-P10 | 任意 M22 native receipt 的跨模式語義拼接 | `NOT_IMPLEMENTED` | 需要新 adapter 與來源定義的雙向校核 |
| M23-P11 | 無界來源的全域有限證書 | `NOT_IMPLEMENTED` | 需要無窮分層、尾部規則或不變量 |
| M23-P12 | Lean／Coq 機械化證明 | `NOT_RUN` | 無形式化核心收據 |

**政策：** 不能將 `UNKNOWN` 直接寫成 `false`，也不能把固定來源壓力測試當作一般定理。
