# AGPM × Moser W13 — Exact One-Knot Piecewise Cayley Certificates

**Version:** 2026-11-16  
**Parent:** W12 Git `70dad4498e1d292c1a2ae76568273a7ed545ee94`  
**W12 pinned receipt:** `06f18183048aa27974efa341934897725568f46540b0bb87fc2902e28d5a7b0d`  
**W12 main certificate:** `07686d03a0e3d2e1aeab467e91bcbeb84a4c63d4b873372a4641fb7e42cace25`  
**Intended branch:** `feat/agpm-moser-w13-piecewise-cayley-bernstein`  
**Proof scope:** `LIMITED_EXACT_FINITE_NET_SE2_CERTIFICATE`, not general Moser optimality or a competitive geometric bound.

## 1. Research result

- W12 baseline support inward `132/65536`; W13 target `136/65536`.
- W12 exact area `109989287425132806388766969/28134997093449142307389440`.
- W13 exact area `21995163560907901284712045/5626999418689828461477888`.
- Full W3 finite dictionary: 1,089 paths, all independently rechecked.
- 65 exact rational Cayley cells (63 inherited; 2 new narrow shifted cells).
- Three exact rational translation control points per path; translations are continuous and affine on each half-cell; two cubic Bernstein certificates prove each half for every real parameter.
- Full profile: 16 paths use the two new angle cells; 1,084 nonconstant piecewise translations.
- Budget profile: 40/1,089 paths only, **not** exhaustive.
- W3 approximation-to-general-curves bridge is an analytic lemma, **not** Lean checked. This release does **not** invoke native AGPM M13, M15, M18 or M20 checkers.

## 2. ZIP contents

The only installable content is under `AGPM_MOSER_W13_DELTA_ONLY/`; it has **14 new files**:

- `docs/agpm/AGPM_MOSER_W13_FORMAL_SOURCE_2026-11-16.md` — complete canonical UTF-8 source.
- `src/eml_t2a/agpm/moser_w13_core.py` — untrusted candidate generator.
- `src/eml_t2a/agpm/moser_w13_prover.py` — source-bound receipt producer.
- `src/eml_t2a/agpm/moser_w13_checker.py` — independent rational geometry and two-segment Bernstein checker; does not import W13 producer/core.
- `examples/agpm_moser_w13_piecewise_cases.json` — deterministic full/budget source cases.
- `scripts/w13_parent_gate.py` — exact W12 parent digest and independent checker gate.
- `scripts/run_agpm_moser_w13.py` — canonical receipt output.
- `scripts/verify_agpm_moser_w13.py` — independent receipt replay.
- `scripts/validate_moser_w13_source.py` — UTF-8, LF, dollar-delimiter verification.
- `scripts/run_moser_w13_windows_validation.ps1` — complete Windows history regression and current test execution.
- `tests/test_moser_agpm_w13_core.py` — exact mathematical conditions.
- `tests/test_moser_agpm_w13_integration.py` — parent, replay, and forged-certificate rejection.
- `evidence/AGPM_MOSER_W13_LOCAL_SMOKE_SUMMARY.json` — model-side testing scope and results.
- `AGPM_MOSER_W13_README_INSTALL.md` — this guide.

`SHA256_DELTA_MANIFEST.json` records all 14 payload SHA-256 hashes; `install_delta.py` verifies exact bytes and refuses any overwrite.

## 3. Windows integration

The W12 parent branch is already committed and pushed. Preserve all M13–M20 ZIP archives and independent RH/BSD worktrees; do not add them to a Moser commit.

Create the branch from pinned W12 `70dad44` in your AGPM working tree, without modifying `main` or the original AGPM files:

```powershell
Set-Location '<WORKSPACE>\AGPM'
git status --short
git switch -c feat/agpm-moser-w13-piecewise-cayley-bernstein 70dad44
```

Unpack the ZIP in an independent directory; run from the unpacked ZIP root:

```powershell
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM'
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM' --apply
```

The installer requires a genuine W12 receipt on the destination, pins its replay SHA and complete main certificate SHA, verifies all 14 new files, rejects any target collisions, and does not access the network.

Then execute the full Windows test and receipt replay (the script produces the W13 reference receipt **before** running tests that read it):

```powershell
powershell -ExecutionPolicy Bypass -File '<WORKSPACE>\AGPM\scripts\run_moser_w13_windows_validation.ps1' -RepoRoot '<WORKSPACE>\AGPM'
```

Expected 929 earlier Moser tests + 67 W13 tests = **996** tests, subject to the actual original Windows tree and Python 3.14.5. `-Quick` skips only the historical W0–W12 test groups, not the W12 parent certificate gate, W13 new tests or full/budget receipt replays.

The W13 runner writes one additional untracked output `evidence/AGPM_MOSER_W13_REFERENCE_REPLAY.json`. This receipt is not included in the additive ZIP; it is generated locally and must be reviewed together with the new files before committing. Do not commit M13–M20 ZIPs.

## 4. Strict epistemic boundary

- The complete profile certifies the stated finite-net source under the W3 approximation premise; it does not prove the Moser optimum or search every curve/container/rotation.
- A failed Bernstein test or finite-angle search is `UNKNOWN` for the original geometric placement question, not a no-placement theorem.
- Python checkers use exact rational operations but are not a formal Lean/Coq kernel.
- The W12 parent must be reverified from its true saved receipt on Windows; a mere matching mock JSON or reported test count is not sufficient.
- No automated Git commit/push/merge is performed by this delta installation or validation script. Use your separate local approved workflow after review.
