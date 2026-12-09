# AGPM–M18｜Quadratic Fiber CAD, Exact Algebraic Sections

**Date:** 2026-11-16. **Parent:** `d8072d78fc42c246f0e6783a4375d5195cbba778` (M17). **Scope:** restricted, well-oriented two-variable real polynomial sign-CAD with degree at most two in `y`; **not** general CAD or Lean/Coq formalization.

The executable research paper is in:

`M18_DELTA_ONLY/paper/AGPM_M18_二次纖維判別式分層與代數曲線CAD證書_正式UTF8.md`

## Package layout

- `M18_DELTA_ONLY/src/agpm_m18/`: exact rational/Sturm core, untrusted receipt producer and independent **high-level** receipt validator. `_m16_checker_ref.py` is an exact byte-pinned M17 low-level mathematical dependency.
- `M18_DELTA_ONLY/fixtures/`: 41 source cases, including 3 deliberate, fully classified `UNKNOWN` sources.
- `M18_DELTA_ONLY/evidence/`: 38 complete source receipts, 3 `UNKNOWN` explanations, frozen deterministic falsification record, validation log.
- `M18_DELTA_ONLY/references/`: 56 original M17 source-to-M18 translation entries (55 accepted, 1 `UNKNOWN`), plus M17 SHA-256 and Git parent commit source contract.
- `M18_DELTA_ONLY/tests/`: 187 exact and adversarial tests.
- `M18_DELTA_ONLY/scripts/`: independent, deterministic, translation and upstream-source verification; Windows full-history script.
- `SHA256_MANIFEST.json`, `verify_release.py`: canonical UTF-8 and file-byte verification.

## Prelocal validation (Python 3.10+ standard library)

From this extracted ZIP root:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH=(Join-Path (Get-Location) 'M18_DELTA_ONLY\src')
python -m unittest discover -s .\M18_DELTA_ONLY\tests -p 'test_*.py' -q
python .\M18_DELTA_ONLY\scripts\check_independent.py
python .\M18_DELTA_ONLY\scripts\check_m17_bridge.py
python .\M18_DELTA_ONLY\scripts\check_determinism.py
python .\M18_DELTA_ONLY\scripts\verify_parent.py
python .\M18_DELTA_ONLY\scripts\check_stress_receipt.py
python .\verify_release.py
```

## Windows 3.14.5 full historical validation

Create an **independent worktree** from the pinned M17 commit, without checking out into the existing Moser worktree:

```powershell
git -C '<WORKSPACE>\AGPM' worktree add -b feat/agpm-m18-quadratic-fiber-cad '<WORKSPACE>\AGPM-M18' d8072d78fc42c246f0e6783a4375d5195cbba778
```

Unpack this package to a separate directory and run from the extracted package root:

```powershell
powershell -ExecutionPolicy Bypass -File .\M18_DELTA_ONLY\scripts\run_local_validation.ps1 -RepoRoot '<WORKSPACE>\AGPM-M18' -FullHistory
```

M18 new tests: 187. Upstream M0–M17 historical tests: 1,679. Combined expected: 1,866. The Python runtime, original repository SHA, and all checks must be reported from the actual Windows run; nothing here claims it was performed by the model environment.

## Claim boundary

`rh_proved=false`, `grh_proved=false`, `bsd_proved=false`, `general_cad=false`, `complete_multivariate_qe=false`, `lean_coq_checked=false`. Real infinite-domain conclusions are limited to the exact signed-cell theorem for the declared well-oriented input family. Sample tests are falsification only. This release does **not** change the repository, Moser, RH, BSD or `main` and does **not** push any branch.
