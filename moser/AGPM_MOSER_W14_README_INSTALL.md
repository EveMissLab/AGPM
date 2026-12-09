# AGPM × Moser W14 — Exact Lipschitz Liftability Pruning

**Parent:** W13 `a353d35ab13e9291b42d47f71c6a8689de27991d` (`feat/agpm-moser-w13-piecewise-cayley-bernstein`).  
**Type:** Add-only delta, no upstream files replaced, no Git push / merge / Actions.  
**Version:** 2026-11-16.  
**Source:** `docs/agpm/AGPM_MOSER_W14_FORMAL_SOURCE_2026-11-16.md` in strict original UTF-8, LF and canonical math delimiters.

## Scope

W3's 1,089 length-one 1-Lipschitz rounding overcover paths are tested using the *necessary* squared minimum-distance conditions between source sampling squares. A strict violation proves that path has **no allowable Lipschitz source**. Exactly **364** paths are excluded, and **725** remain **not ruled out**. The retained paths need NOT all have source lifts.

All 725 retained paths have independently checked full-Cayley-interval SE(2) placements in the strictly convex eight-facet rational container at support erosion `2048/65536`. Sixteen of the retained paths use four-segment continuous translation certificates; the others use two. The area decreases from `21995163560907901284712045/5626999418689828461477888` (W13) to `1046316511577887729223579/284191889832819619266560` (W14), approximately 5.81%. This is **not** an optimal Moser proof or a competitive new upper bound. The W3 analytic interpolation bridge is an explicit, not Lean-checked mathematical prerequisite.

## Installation (Windows)

1. Confirm parent W13 has been committed and pushed at `a353d35`; verify your local W13 worktree is clean. Do not stage AGPM M13–M21 ZIP files.
2. Create the new branch from W13: 

```powershell
cd '<WORKSPACE>\AGPM'
git switch -c feat/agpm-moser-w14-lipschitz-liftability a353d35
```

3. Extract the W14 archive outside the AGPM repository, e.g. under `<WORKSPACE>\AGPM_Moser`, and run **from the extracted archive root**:

```powershell
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM'
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM' --apply
```

The first invocation only verifies SHA-256, parent receipt, file presence and overwrite policy; the second adds files without replacing any originals. A second `--apply` must fail closed.

4. Validate from the installed repository:

```powershell
powershell -ExecutionPolicy Bypass -File '<WORKSPACE>\AGPM\scripts\run_moser_w14_windows_validation.ps1' -RepoRoot '<WORKSPACE>\AGPM'
```

Optional rapid verification without W0–W13 regression:

```powershell
powershell -ExecutionPolicy Bypass -File '<WORKSPACE>\AGPM\scripts\run_moser_w14_windows_validation.ps1' -RepoRoot '<WORKSPACE>\AGPM' -Quick
```

Full validation replays W13 original parent and W0–W13 (996 tests), then W14 (79 tests) and both W14 receipts. Expected total: **1,075** tests, all to be measured on Windows Python 3.14.5; this ZIP itself is not a Windows acceptance claim. W14 generated `evidence/AGPM_MOSER_W14_REFERENCE_REPLAY.json` is an **extra** expected result, not one of the additive delta files; commit only after it passes.

## Safety and proof status

- Parent W13 replay is pinned by SHA-256 `a5552cd15b766227d9bf88776a9ed113e9c4b46b42086c9b91661ea6dfb498c1`; original full W13 main certificate SHA-256 is also pinned.
- The standalone W14 checker does **not** import the W14 producer/core. It reconstructs all 1,089 paths, the 364 exact exclusion proofs, the 725 kept indices, strict polygon geometry, motion knots, and every Bernstein cubic inequality.
- `40`-retained-path budget example is **not a global claim**.
- No proof of Moser optimality, all-angle optimality, source liftability sufficiency, new competitive covering bound, RH, BSD, or Lean/Coq formal verification is claimed.
- No changes or merges to AGPM main/canonical M13–M21, RH, BSD or unrelated worktrees. Windows execution must be independently reported.
