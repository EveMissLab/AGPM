# AGPM-M0：EML-T2A 新增模組整合包

目標現有倉庫：<https://github.com/kakon77777-commits/EveMissLab-Theory-to-Algorithm>

此壓縮包保留與現有倉庫一致的路徑樹，可在取得該倉庫 clone 之後將本包內容**複製到倉庫根目錄**，建議於新分支 `feat/agpm-m0-geometric-certificates` 進行。**未直接寫入 GitHub。** 不應刪除、取代任何原有檔案。

來源目錄與用途：

- `src/eml_t2a/agpm/`：新模組，僅採有理數與可驗證 π 上下界。
- `docs/agpm/`：AGPM-M0 演算法契約（不是原始論文正典）。
- `tests/test_agpm_m0.py`：十項單元測試，包括有限網格交叉核對。
- `scripts/run_agpm_m0.py`：產生證據 JSON。
- `evidence/AGPM_M0_REFERENCE_REPLAY.json`：預先在本包環境生成的範例輸出。

驗證：

```bash
python -m unittest discover -s tests -p 'test_agpm_m0.py' -v
python scripts/run_agpm_m0.py
```

**重要限制：** 證書只涉及所列有限維、二維幾何條件。尚未建立獨立形式證明器、未將 AGPM 的所有主張機械化，也不構成 RH 或 GRH 證明。原始 `main` 與其他研究倉庫皆保持不動。
