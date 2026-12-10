# Audit status

This package was independently audited on 2026-12-10. See [../audits/2026-12-10/](../audits/2026-12-10/README.md).

| Claim | Verdict |
|---|---|
| HYB50, area 0.2456899954… | Conditional pass: the finite certificate was replayed three ways; the continuous reduction relies on Keller §4 and is not formalized for this quadrilateral |
| K4-09992x, area 0.2459382633… | Conditional pass, same condition |
| K4-09996x, area 0.2461352108… | Conditional pass, same condition |
| Open Problem 6.7, t* > 6.85° | Pass, with exact containment giving t* ≥ 6.8518° |

The package README below is the authors' original text and is pinned by `SHA256_MANIFEST.json`. Two corrections to it:

- "Keller's quadrilateral floor (0.245602)" is AGPM's own figure; it does not appear in Keller's paper.
- "World record" holds only relative to the published literature as checked on 2026-12-10, and only conditionally.

In this public edition, the smoke test lives at `tests/test_moser_world_record_smoke.py`. It was adjusted for this folder layout; no other file was changed.
