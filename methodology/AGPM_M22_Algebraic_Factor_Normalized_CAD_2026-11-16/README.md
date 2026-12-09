# AGPM–M22：高次代數基底、泛型共同因子與統一次結果式證書

本封包是 **AGPM–M22 的追加式研究與工程交付**，不是對 M0～M21 正典的覆寫，也不是一般 CAD 的證明。

**正確父版本：** `kakon77777-commits/AGPM` 的 `feat/agpm-m21-quadratic-algebraic-higher-fiber-cad`，已修補提交 `1342e2f8bd64ec1204bda515d2141c411507e712`。禁止以未修補的 M21 舊 ZIP 取代父版。

## 文件

- `M22_DELTA_ONLY/paper/`：完整 UTF-8 Markdown 學術原稿，僅 `$...$`、`$$...$$` 數學原始碼，LF、無 BOM。
- `M22_DELTA_ONLY/src/agpm_m22/`：受限二維 CAD 的新因子見證、二至四次代數數域、來源證書生產器與獨立 Checker。
- `M22_DELTA_ONLY/vendor/`：**精確相同來源位元組**的 M20／M21 低層依賴；SHA 綁定到 M21 已驗收版本。
- `M22_DELTA_ONLY/fixtures/`：46 份歷史 M21 來源與 8 份新增高次／退化來源。
- `M22_DELTA_ONLY/evidence/`：54 份完整證書、來源索引、額外否證與可重播驗收收據。
- `M22_DELTA_ONLY/tests/`：140 項來源回歸、根隔離、精確域、反篡改測試。
- `M22_DELTA_ONLY/docs/`：可執行契約、證明責任帳本、Windows 驗收及信任邊界。
- `M22_DELTA_ONLY/scripts/`：獨立 Checker、決定性重播、M21 回歸、有限否證、SHA/Git 祖先檢查及 Windows 一鍵驗收。
- `SHA256_MANIFEST.json` + `verify_release.py`：發行檔案完整性與 canonical UTF-8 檢查。

## 本輪結果

| 項目 | 數量 |
|---|---:|
| 全部來源（均得到受限完整證書） | 54 |
| M21 原來成功，真值不變 | 42 |
| M21 原 UNKNOWN，M22 首次認證 | 4 |
| 全部新加入來源 | 8 |
| M22 新路線二維符號胞 | 424 |
| 代數基底地址 | 7 |
| 高次垂直實根地址 | 179 |
| 單元與對抗測試 | 140 |
| 有限否證壓力來源 | 24 |
| 額外 SymPy 根數交叉核對 | 12 |

以上只是**此 54 份來源在本輪明示語言與預算內的結論**，不是任意代數曲線的完備 CAD。已確認的數學方法依賴古典 CAD 投影定理、Sturm 定理及 Gauss 引理，仍未取得 Lean／Coq 形式化證明。`RH=false`、`GRH=false`、`BSD=false`、`LEAN=false`、`GENERAL_CAD=false`。

## 本環境直接重播

在 ZIP 解壓後的封包根目錄執行：

```bash
export PYTHONPATH="$PWD/M22_DELTA_ONLY/src:$PWD/M22_DELTA_ONLY/vendor"
python -m unittest discover -s M22_DELTA_ONLY/tests -p 'test_*.py' -q
python M22_DELTA_ONLY/scripts/check_independent.py
python M22_DELTA_ONLY/scripts/check_m21_bridge.py
python M22_DELTA_ONLY/scripts/check_determinism.py
python M22_DELTA_ONLY/scripts/check_stress.py
python M22_DELTA_ONLY/scripts/verify_parent.py
python M22_DELTA_ONLY/scripts/validate_canonical_math.py
python verify_release.py
```

## Windows 3.14.5 本地全歷史驗收

從 M21 的 `1342e2f8` 建立新的隔離 worktree，再以已解壓 ZIP 的目錄執行：

```powershell
powershell -ExecutionPolicy Bypass -File .\M22_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM-M22' -FullHistory
```

預期 M22 140 項與 M0～M21 歷史 2,454 項，合計 **2,594 項**。以 Windows 實際 stdout 及退出碼為準；封包**不**自行 `git commit`、`push` 或 `merge`，亦不修改 Moser、RH、BSD 或 `main`。

在此模型環境只驗收 Python 3.13.5；Windows 本地全歷史驗收必須另外執行才能升級地位。
