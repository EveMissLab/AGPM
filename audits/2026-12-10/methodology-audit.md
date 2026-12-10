# AGPM methodology M0–M28 — hostile audit

Independent audit by Claude (Anthropic), 2026-12-10, run on a copy of `methodology/` as first published. A delegated reviewer did the bulk of it; the lead reviewer re-checked the key findings directly (F1 reproduced; M28 Lean compiled, see the addendum).

**Status in this repository:** F1, F3 and F4 are fixed in the commit that added this audit. After the fix, all 16 M13–M28 `verify_release.py` pass, and so do all 16 one-click `run_local_validation.ps1` runs. F9 (pytest helper artifact) is fixed by a `tests/conftest.py`. F2 is kept on purpose: the pins record provenance in the private repository. F5 (shared-kernel wording) and F7 (README) are addressed by notes in this audit and at the top of `methodology/README.md`; the milestone documents themselves are unchanged.

## Bottom line
- **Mathematics.** No soundness error found.
  - About 8,000 random cases were checked against oracles that share no code with AGPM.
  - All 318 shipped CAD receipts (M16–M22) agree with an independent SymPy/mpmath oracle.
  - The checkers rejected all 111 tampered certificates.
  - No floats appear in any proof path.
- **Replays.** The M0–M12 replays are byte-identical to the shipped evidence.
- **Tests.**
  - M0–M12: 680 tests pass. The single pytest error is an artifact: a leftover `test` helper in `test_agpm_m12.py`.
  - M13–M28: per-milestone test counts reproduce the README totals.
- **Public packaging is broken for M13–M28 (F1).** `verify_release.py` fails in all 16 milestones on the public copy, but all 16 pass on the private `836d9ddc`.

## Verdicts
| M | Claim | Verdict | Demo? |
|---|---|---|---|
| M0 | Exact rational cells, Machin π bounds, annulus classification | PASS | **yes** |
| M1 | Restricted formula language with checked proof trees | PASS | **yes** |
| M2 | Symbolic transport to the open disk | CONDITIONAL: the checker imports from its producer; the homeomorphism lemma is paper-only | no |
| M3–M10 | Micro π-cells; joint certificates; adaptive search; finite/affine fiber quantifiers; Fourier–Motzkin; 2–4 fibers | PASS | M8 **yes**, M5 medium |
| M11 | Budgeted plan selection | PASS (correctness only; no speed claim) | no |
| M12 | Cost audit | PASS | no |
| M13 | Farkas linear certificates | CONDITIONAL (F1) | **yes** |
| M14 | SOS/preordering inclusion | CONDITIONAL (F1) | **yes** |
| M15 | Univariate Sturm decision | CONDITIONAL (F1, F3) | **best** |
| M16, M17 | Restricted "vertical affine CAD" | CONDITIONAL (F1 + wording) | medium |
| M18–M22 | Quadratic to degree-4 fibers, algebraic bases | CONDITIONAL (F1, F5) | no |
| M23 | Box base + affine-z fiber | CONDITIONAL (F1) | medium |
| M24–M27 | Proof graphs, obligations, incremental recertification | CONDITIONAL (F1) | no |
| M28 | Formal IR + Lean 4 export | CONDITIONAL (F1, F4); see addendum | no |

## Findings
- **F1 (HIGH, public derivation).** Two causes:
  - Each M13–M28 manifest still lists the excluded `paper/*.md`, and M23 requires a paper to exist.
  - The 26 rewritten digests kept their old `bytes` sizes; for example M13 README is listed as 1,968 bytes but is actually 1,960.
  - `PUBLIC_EDITION.md` mentions neither.
- **F2 (MEDIUM).** Six cross-milestone upstream pins are now stale in the public edition only: M14→M13, M16→M15 ×2, M17→M15/M16, M18→M17.
- **F3 (MEDIUM, also in private).** `run_local_validation.ps1` in M15 cannot parse because of `"$LASTEXITCODE: ..."`. Fix: `${LASTEXITCODE}:`.
- **F4 (MEDIUM, also in private).** `tests/test_m28.py:64` calls `read_text()` with no encoding, so it fails under cp950. It passes with `PYTHONUTF8=1`.
- **F5 (MEDIUM, wording).** "Independent checker" overstates M18–M22: they share the producer's kernel. M13, M14, M15 and M23 really are producer-free.
- **F6 (LOW).**
  - Public and private share the same 29 stale SHA entries, not the 54 stated in `PUBLIC_EDITION.md`.
  - The root `verify_sha256_manifest.py` fails by design on the current tree.
- **F7 (MEDIUM, docs).**
  - The root README advertises `paper/` and "314 unit tests"; the actual counts are 680 for M0–M12 and about 4,300 for M0–M28.
  - There is no single entry point.
- **F8 / F9 (LOW).** The M2 checker imports its producer, and there is a pytest helper artifact.

## Wording to avoid → use
- "AGPM proves …" → "AGPM issues machine-checkable certificates for restricted geometric statements; anything outside the language returns UNKNOWN."
- Unqualified "CAD" for M16–M22 → "Exact two-variable sign decomposition for restricted families (y-degree ≤ 4, x-coefficient degree ≤ 2), checked cell by cell."
- "All sources certified" → "All 54 sources in the M22 test set received certificates; this is not a completeness result."
- "Independent checker" for M18–M22 → "Re-verifying checkers on a shared exact-arithmetic kernel."
- M28 "Lean bridge / formal verification" → "Proof graphs exported as Lean 4 source files with geometric facts as explicit premises."
- M13 "Global geometric proof gateway" → "Farkas certificates for unbounded rational polyhedra."
- Speed claims for M11/M12 → none.

## Demo candidates
M15 Sturm decider (∃x∈[0,2]: x²=2), M13 Farkas disjointness, M0/M1 π-annulus, M14 SOS inclusion, M8 exact Fourier–Motzkin.

## Addendum: M28 Lean compiled
On Lean 4.36.0, `Basic.lean` plus all 13 `Certificates/*.lean` compile with exit 0. Every theorem prints "does not depend on any axioms". The content is propositional only: each certificate takes the geometric facts as hypotheses (`Atom` literals), and the generated header itself says "THIS IS NOT A PROOF OF M25 NUMERICAL FACTS". Accurate wording: "Proof-graph structure exported to Lean 4 and kernel-checked; geometric facts enter as explicit premises."
