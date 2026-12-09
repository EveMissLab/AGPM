# AGPM–M27｜跨版本增量證明再認證可執行契約

版本 1.0，2026-11-18。唯一父 Git 提交：`dd59a03e62b0abeef12d71e389a4c4b92a2e69c4`（AGPM–M26）。

## 正確性先決條件

1. 每一次驗收必須在同一次執行中，先以**未修改的 M26 原版完整 Checker** 通過 `before` 的每個節點與獨立定理出口。歷史快取、已儲存 `PASS` 字串及來源 SHA-256 不能代替此步驟。
2. 對原版 M26 Checker、M26 producer／export checker 與其 M13／M15／M20～M25 數學程式建立 39 筆 byte-identical SHA-256 來源釘選；M27 Checker 每次驗證均重新核對這些檔案。核對實際工作樹需另執行 `verify_parent.py --repo-root`。
3. 僅支援**同一個 M26 `graph_id`**、相同 M26 `schema`／`method`／`parent_commit`／`scope_guards`、保留 M26 原生規則語義的兩個版本。任意版本升級、M25 API 契約改變或 M13～M25 來源翻譯改變均不得在本路線重用。
4. `after` 可以增刪節點、改動節點依賴、替換完整 M25_NATIVE 來源、調整拓撲順序和根節點，但 M26 尺寸、型別、拓撲、根主張、假設帳本與出口不變條件必須全部成立。

## 增量有效性判定

每個新節點按**全欄位嚴格型別化相等**比較舊節點，而非只比較其雜湊。若無相同 ID 或內容改變，標記為直接失效；若任意前提已失效，則將其後繼標記為傳播失效。所有新圖節點都要經過拓撲與作用域檢查。未受影響節點只引用本次剛驗證舊圖的 `claim`；其餘依 M26 八個原生推論規則重新推導。改變的 `M25_NATIVE` 葉必須再次調用 M25 原版獨立 Checker。

輸出列出 `added`、`removed`、`modified`、`recomputed`、`reused` 的完整 ID 集合，以及每個重用節點的列雜湊、主張雜湊、來源雜湊（只限 M25_NATIVE）與唯一可信版本指紋。雜湊是收據與內容稽核，**不是推論規則**。

## 證明與定理出口

`after` 仍須由 Checker 重新導出每個受影響節點的型別化命題及未解除假設。`CLOSED` 當且僅當根的局部假設上下文為空；否則 `CONDITIONAL`。變更根節點可在零個節點失效的情況下改變狀態，因此狀態必須從**新根**重新讀取而非從舊狀態繼承。

`after.export` 必須完全等於新圖對新根的固定依賴祖先閉包（保留新圖拓撲序），其 SHA、來源綁定、根主張與開放假設帳本都要重新驗證。受信任的先前節點只能從剛驗證的 `before` 借用，不能引用前一輪未核實的快取收據。

`SAME_THEOREM` 僅代表根主張在型別化來源及假設脈絡下完全相同；不代表一般數學等價判定。

## 官方限制與拒絕

- `before` 全量驗證失敗：`REJECT`。
- M26 可信程式庫來源與釘選版本不同：`REJECT`。
- 前提變更、M25_NATIVE 來源變更、假設解除變更：僅可重新執行對應受影響節點，重新驗證不通過則 `REJECT`。
- 非法 M26 來源、未閉合的原始圖、不合法宣稱、循環、偽造範圍：`REJECT`。實驗性 producer 的 `UNKNOWN` 不表示數學命題為假。
- 持久快取無重新驗證、任意模組升級、任意新型推論規則、一般 CAD、Lean／Coq、全域最短證明、全域最優增量成本：均**未**獲本版認證。

## Windows 驗收

從 M26 已驗收父提交建立獨立 worktree，將 M27 封包解壓至單獨目錄；執行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\M27_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM-M27" -FullHistory
```

本輪預期新測試 363 項；M0～M26 歷史 3,813 項；完整合計 **4,176 項**。Windows 實測必須以本地實際輸出為準。腳本不提交、不推送、不合併、不覆寫 M26 或其他分支。
