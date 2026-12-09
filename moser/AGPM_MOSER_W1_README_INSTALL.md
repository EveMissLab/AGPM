# AGPM × Moser W1 — local additive delta

Requires **AGPM M1–M12 source APIs and Moser W0 installed on a clean local W0 branch**. W1 does not edit `main`, `paper/`, RH R19/R20 or existing source files. It adds files to the *currently checked-out local branch* only. Default installer is dry run; the actual installer rejects all existing destinations.

## Recommended git baseline (Windows PowerShell)

In `<WORKSPACE>\AGPM`, on `feat/agpm-moser-w0-exact-finite-placement`, review and commit **W0 only** first. Do not commit unrelated artifacts or switch an uncommitted worktree. For example:

```powershell
git status --short
git add -- src/eml_t2a/agpm/moser_w0_core.py src/eml_t2a/agpm/moser_w0_prover.py src/eml_t2a/agpm/moser_w0_checker.py
git add -- README_INSTALL.md docs/agpm/AGPM_MOSER_W0_FORMAL_SOURCE_2026-11-15.md examples/agpm_moser_w0_sample.json
git add -- scripts/run_agpm_moser_w0.py scripts/verify_agpm_moser_w0.py scripts/run_moser_w0_windows_validation.ps1 scripts/validate_moser_w0_source.py
git add -- tests/test_moser_agpm_w0_core.py tests/test_moser_agpm_w0_integration.py evidence/AGPM_MOSER_W0_LOCAL_SMOKE_SUMMARY.json evidence/AGPM_MOSER_W0_REFERENCE_REPLAY.json
git diff --cached --stat
git commit -m "feat(agpm-moser): validate W0 finite placements locally"
git switch -c feat/agpm-moser-w1-affine-continuum
```

Before the `git commit`, inspect staged changes and confirm the W0 acceptance report corresponds to the local environment. If the branch name already exists, choose a new local name.

## Install W1 (from extracted W1 ZIP folder)

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

W1 is **add-only**. The preflight verifies the manifest, exact SHA-256, destination collisions and the presence of W0/M1 prerequisites. It never downloads data, runs Git commands or modifies branch refs. Applying twice will refuse overwrites.

## Windows acceptance (inside extracted W1 ZIP folder or full worktree)

```powershell
powershell -ExecutionPolicy Bypass -File "<WORKSPACE>\AGPM\scripts\run_moser_w1_windows_validation.ps1" -RepoRoot "<WORKSPACE>\AGPM"
```

The script validates the formal Markdown source, reruns W0 tests, runs W1 core and genuine AGPM-M1 integration tests, generates a JSON receipt, and independently replays it. The final W1 PASS must contain **no skipped integration tests**; the runner is configured to fail if the upstream AGPM-M1 files are unavailable.

## Claim scope

`ACCEPTED_CONTINUUM_AFFINE_FAMILIES` means universal quantification over the three specifically declared affine families and their parameter intervals. It does **not** mean universal quantification over all unit-length curves and it is not a Moser upper bound. The W1 aggregate certificate is for the reflection-permitting E(2) convention; families requiring handedness=-1 do not automatically hold for the orientation-preserving SE(2) convention.

## Branch policy

After acceptance, commit only W1 additions to the new local branch. Never push or merge without a separate user decision. Suggested `git diff --stat` against the W0 commit should show additions only. Do not change RH R19/R20 branches.
