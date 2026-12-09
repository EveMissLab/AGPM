# AGPM × Moser W0 — Additive-only delta

- **Target repository:** `kakon77777-commits/AGPM`
- **Target API:** AGPM M1 exact-rational API, present in M0–M12 and RH-R19 branch lineage.
- **No file overwrite, no GitHub write, no remote CI.** This package is not yet installed in your Windows repository.
- **Claim scope:** only five supplied length-one rational polylines in the sample; **no Moser global bound**.
- **Canonical research note:** `docs/agpm/AGPM_MOSER_W0_FORMAL_SOURCE_2026-11-15.md`.

## Safe integration (Windows PowerShell)

First, ensure your AGPM worktree is clean. Prefer a **new local feature branch**; do not overwrite the RH-R19 research branch or merge these changes into `main` implicitly.

After extracting the ZIP, from the directory containing `install_delta.py`:

```powershell
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM"
python .\install_delta.py --repo-root "<WORKSPACE>\AGPM" --apply
```

The first command is a **dry run** and verifies all SHA-256s. The second copies only new file paths and refuses to overwrite any existing file.

Then in the AGPM repository:

```powershell
Set-Location "<WORKSPACE>\AGPM"
$env:PYTHONPATH="src"
python -B -m unittest discover -s tests -p "test_moser_agpm_w0_*.py" -v
python -B scripts/run_agpm_moser_w0.py
python -B scripts/verify_agpm_moser_w0.py
```

Or execute the same sequence in one PowerShell entry point:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_moser_w0_windows_validation.ps1 -RepoRoot "<WORKSPACE>\AGPM"
```

For a wider regression, optionally run your existing AGPM M0–M12 suite separately. These commands do not push GitHub changes.

## What to expect

- The integration tests require upstream AGPM's original `m1_prover.py`, `m1_checker.py`, `m1_formula.py`, and `core.py`.
- The 19 W0 exact-core tests are self-contained. Ten integration tests exercise actual AGPM M1 certificates, source mutation and claim rejection. If the 10 integration tests are skipped, **the result is not AGPM integration acceptance**; the standalone runner must pass.
- `run_agpm_moser_w0.py` creates **one new** `evidence/AGPM_MOSER_W0_REFERENCE_REPLAY.json` locally, containing M1 receipts for every sample vertex. If the independent checker rejects it, the runner does not write a PASS receipt.
- Do not infer global cover from the sample's square area, the number of tested curves, or the absence of counterexamples.
