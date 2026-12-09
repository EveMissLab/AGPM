# AGPM–Moser–Kakeya Method Transfer R00

This is a method-transfer research package, **not a completed solution to Moser's worm problem**.

- Canonical UTF-8 LF source: `research/AGPM_Moser_Kakeya_Method_Transfer_R00_20261123.md`
- Exact rational overlap certificate: `certificates/overlap_certificate.json`
- Independent stdlib verifier: `code/geometry_cert.py`
- Regression tests: `code/test_geometry.py`
- Source audit and digest: `meta/SHA256SUMS.txt`

To verify:

```bash
cd code
python -m unittest discover -v
python geometry_cert.py ../certificates/check_rebuild.json
cd ..
python meta/verify_package.py
```

No Lean kernel or independent proof of the missing scale-uniform Moser overlap bound is claimed.

Historical source documents are retained without rewriting in `references/user_history/`. The primary Wang–Zahl and OpenAI PDFs are linked, not redistributed, in `references/modern_primary/README.md`.
