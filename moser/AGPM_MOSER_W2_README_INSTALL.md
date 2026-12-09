# AGPM × Moser W2 — additive local integration

Prerequisites: AGPM M1–M12 (`feat/agpm-m12-cross-strategy-cost-audit`, commit `6ff0ba2`), accepted W0 commit `cefe79a`, plus locally accepted W1 additions. W2 never edits AGPM `paper/`, any RH-R19/R20 branch or existing AGPM-Moser W0/W1 code. This package is an **add-only delta**; W2 is a bounded proof system and not a global solution to the Moser worm problem.

## 1. Local branch isolation

On the W1 branch `feat/agpm-moser-w1-affine-continuum`, review `git status --short` and `git diff --stat` and commit **only** the accepted W1 new files and W1 reference receipt before creating a W2 branch. Suggested:

```powershell
cd '<WORKSPACE>\AGPM'
git status --short
# Carefully inspect and stage the accepted W1 files only before commit.
git add -- docs/agpm/AGPM_MOSER_W1_FORMAL_SOURCE_2026-11-15.md examples/agpm_moser_w1_affine_families.json
# Stage W1 scripts/tests/src/evidence only by reviewing each path.
git diff --cached --stat
git commit -m "feat(agpm-moser): validate W1 continuum affine placements locally"
git switch -c feat/agpm-moser-w2-robust-tubes
```

If W1 is already committed, simply create the W2 branch from that accepted commit. Do not force branch recreation or push or merge automatically.

## 2. Install W2 from the extracted ZIP folder

```powershell
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM'
python .\install_delta.py --repo-root '<WORKSPACE>\AGPM' --apply
```

Preflight requires genuine AGPM M1 and W0/W1 modules, verifies 13 exact file SHA-256 digests, refuses destination collisions and parent symlinks, and performs no Git actions or network calls. `--apply` copies only newly added files.

## 3. Windows source/engineering validation

```powershell
powershell -ExecutionPolicy Bypass -File '<WORKSPACE>\AGPM\scripts\run_moser_w2_windows_validation.ps1' -RepoRoot '<WORKSPACE>\AGPM'
```

This runs W0 and W1 regressions; runs W2 core and genuine AGPM-M1 integration/attack tests; creates the W2 receipt `evidence/AGPM_MOSER_W2_REFERENCE_REPLAY.json` and independently verifies it. **Do not treat this package as locally Windows-accepted until these commands have actually passed in your AGPM worktree.**

## 4. Exact scope

- Source includes 3 W1 affine families across 4 parameter cells; each carries an Euclidean uniform-distance tube radius `1/128`.
- The test container is the enlarged rational square `[-1/64,65/64]^2`, area `1089/1024`; **no new Moser upper bound** is claimed.
- One parameter cell uses reflection and is therefore `E(2)` only; the other three cells are `SE(2)` placements.
- Independently derived mesh approximation bound is `1/(2*128)+1/256=1/128` for all normalized 1-Lipschitz curves; **there is no certificate that the finite net of these curves lies in the 3 declared tubes**.
- `global_moser_proved`, `all_unit_length_curves_covered`, `complete_finite_net_certified`, `external_bound_improved` and `lean_machine_checked` remain `false`.

## 5. Provenance / execution limits

The prepackaged smoke summary describes a Linux/Python compatibility-shim test, not genuine AGPM-M1 nor local Windows execution. The W2 checker delegates base W1 and AGPM-M1 proof checking to the already-verified modules and independently recomputes the new W2 margin and mesh arithmetic. It is not a separate Lean or Coq mathematical kernel. Submit W2 only after local acceptance and review; do not push or merge into `main` by default.
