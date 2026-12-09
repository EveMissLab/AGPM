# AGPM–M27 | Incremental Proof Maintenance and Cross-Version Recertification

父基準：已驗收 AGPM–M26 Git SHA `dd59a03e62b0abeef12d71e389a4c4b92a2e69c4`。

本研究使用**完整驗證舊圖 + 嚴格增量重算新圖**的安全契約，為限定的 M26 有型別 DAG 提供可檢查的跨版本差分收據。並非跳過舊版核驗、使用不受信任快取、一般 CAD、Lean／Coq 或全域最優演算法。

主要目錄：`src/agpm_m27/` 是增量 Checker 與不可信 producer；`vendor/` 是 byte-pinned 的 M26/M25/M24 等舊版實作；`fixtures/m26_native/` 是原版 43 張圖；`evidence/` 是固定 63 組版次收據；`paper/` 為正式 UTF-8 Markdown；`docs/` 記錄數學證明責任與 Windows 驗收。

本環境 Python 可從**封包根目錄**依序執行：

```bash
PYTHONPATH=M27_DELTA_ONLY/src:M27_DELTA_ONLY/vendor python -m unittest discover -s M27_DELTA_ONLY/tests -p 'test_*.py' -q
python M27_DELTA_ONLY/scripts/check_independent.py
python M27_DELTA_ONLY/scripts/check_stress.py
python M27_DELTA_ONLY/scripts/check_determinism.py
python M27_DELTA_ONLY/scripts/verify_parent.py
python verify_release.py
```

Windows 3.14.5：詳見 `docs/WINDOWS_LOCAL_ACCEPTANCE.md`；本包不含自動 Git commit／push／merge 功能。
