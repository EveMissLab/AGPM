# AGPM × Moser W3 — Exact Finite Net Exhaustion / Add-only Delta

**Status:** W3 local Linux Python 3.13.5 replay passed. Windows Python 3.14.5 integration **not yet executed**; no GitHub push/merge/commit performed.

## Compatibility

Parent: the **already locally validated and committed** `feat/agpm-moser-w2-robust-tubes` branch, which itself descends from `feat/agpm-moser-w1-affine-continuum` (`e837305` per supplied local report), W0 (`cefe79a`), and AGPM M12 (`6ff0ba2`). W2 commit SHA will be established by the Windows user, **not** invented here.

This release adds 13 files and does not overwrite AGPM M0–M12, W0–W2, RH branches, or main.

## Contents

- `docs/agpm/AGPM_MOSER_W3_FORMAL_SOURCE_2026-11-15.md`: complete UTF-8 mathematics and scope guards.
- `src/eml_t2a/agpm/moser_w3_core.py`: rational mesh and deterministic superset enumeration.
- `src/eml_t2a/agpm/moser_w3_prover.py`: untrusted producer and deduplicated M1 witness receipts.
- `src/eml_t2a/agpm/moser_w3_checker.py`: separate dictionary reconstruction and M1 witness audit; imports neither W3 core nor W3 producer.
- `examples/agpm_moser_w3_finite_dictionaries.json`: 3 positive/negative/budget scenarios.
- `tests/test_moser_agpm_w3_core.py`, `tests/test_moser_agpm_w3_integration.py`: 78 tests including false-claim/forged-receipt rejection.
- `scripts/run_agpm_moser_w3.py`, `scripts/verify_agpm_moser_w3.py`: deterministic reference receipt and independently replayed JSON.
- `scripts/validate_moser_w3_source.py`, `scripts/run_moser_w3_windows_validation.ps1`: canonical source + Windows regression.
- `evidence/AGPM_MOSER_W3_LOCAL_SMOKE_SUMMARY.json`: Linux-only smoke status.

## Three example profiles

| profile | processed/total | distinct vertices | M1 accepted | negative vertices | status |
|---|---:|---:|---:|---:|---|
| `coarse_complete_square` | 1089/1089 | 81 | 81 | 0 | `COARSE_NORMALIZED_CLASS_COVER_CERTIFIED` |
| `limited_budget_square` | 40/1089 | 36 | 36 | 0 | `NOT_EXHAUSTED` |
| `narrow_identity_failure` | 1089/1089 | 81 | 1 | 80 | `INSUFFICIENT_IDENTITY_PLACEMENT` |

The successful square has **area 9**. It proves at most a **trivial, noncompetitive** upper-bound example for normalized unit-length curves, conditional on the elementary analytic lemmas set out in the source. It is weaker than the immediate square of area 4 and much weaker than literature results. **No optimal Moser result, no counterexample, no improved competitive bound, and no Lean/Coq kernel proof** is claimed.

## Windows local use (PowerShell)

Before installing W3, commit W2 as a local branch (do not merge into main):

```powershell
cd "<WORKSPACE>\AGPM"
git status --short
git add docs/agpm/AGPM_MOSER_W2_FORMAL_SOURCE_2026-11-15.md src/eml_t2a/agpm/moser_w2_core.py src/eml_t2a/agpm/moser_w2_prover.py src/eml_t2a/agpm/moser_w2_checker.py tests/test_moser_agpm_w2_core.py tests/test_moser_agpm_w2_integration.py scripts/run_agpm_moser_w2.py scripts/verify_agpm_moser_w2.py scripts/validate_moser_w2_source.py scripts/run_moser_w2_windows_validation.ps1 examples/agpm_moser_w2_robust_tubes.json evidence/AGPM_MOSER_W2_REFERENCE_REPLAY.json evidence/AGPM_MOSER_W2_LOCAL_SMOKE_SUMMARY.json AGPM_MOSER_W2_README_INSTALL.md
git commit -m "feat(agpm-moser): validate W2 robust tube certificates"
git switch -c feat/agpm-moser-w3-finite-net-exhaustion
```

**If W2 is already committed or the branch differs, inspect Git status and do not repeat these commands blindly.**

Unzip this W3 package **outside** the AGPM source root, then within the extracted package:

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

Then from any PowerShell working directory:

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w3_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

The 13 added sources are new/untracked until the user commits W3. Running `run_agpm_moser_w3.py` creates **one additional generated receipt** at `evidence/AGPM_MOSER_W3_REFERENCE_REPLAY.json` which is intentionally *not* packaged into the add-only manifest. Inspect results before local commit. No auto-push or GitHub Actions.

## Local exact sample receipt fingerprint

For the provided examples, exact source and JSON serialization produce SHA-256 `2f6210af112f960a7b68543e2066d927c3b00a7d6625d7de1582a786c94fb3ef` when using `moser_w0_core.digest(receipt)`. Confirm again on Windows.

## Proof-chain boundaries

The producer's positive verdict is not automatically trusted. The checker reconstructs the entire declared dictionary, validates per-vertex contracted halfspaces, and independently checks each AGPM-M1 proof. The mathematical Lipschitz/dictionary approximation theorem is stated and proved in the Markdown but is not Lean/Coq machine-checked. Unprocessed paths and missing identity-placement margin cannot be promoted to global conclusions.
