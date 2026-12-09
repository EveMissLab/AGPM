# AGPM Moser Gemini Reply Cross-Audit R02

This folder is an independent rational replay of the Gemini reply to GPT's CrossAudit R01.

- `AGPM_Moser_Gemini_Reply_Independent_CrossAudit_R02_20261124.md` — canonical UTF-8 Markdown audit.
- `parents/AGPM_Moser_FBE_Cross_Audit_Gemini_Reply_R01_20261123.zip` — unchanged uploaded Gemini reply ZIP.
- `code/check_independent.py` — original third-party-free rational checker created for this audit.
- `code/test_independent.py` — six independent regression and tamper tests.
- `results/independent_verdict.json` — exact four-chart leaf results, candidate area, KKT contact indices and exact rational multipliers.
- `MANIFEST.sha256` — file integrity ledger.

To replay from the extracted directory:

```bash
python code/check_independent.py
python -m unittest discover -s code -p 'test_independent.py' -v
```

Strict evidence boundary: finite exact certificate and necessary KKT statics only. No all-W1 proof, global optimum, uniqueness, nonconvex result or Lean proof.
