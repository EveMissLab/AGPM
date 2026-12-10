# AGPM Moser search line — hostile audit (W0–W20, ADS R02–R04, FBE R00–R04, SNAIL R01, KT-R01)

Independent audit by Claude (Anthropic), 2026-12-10, run on a copy of `moser/`. A delegated reviewer did the bulk of it. The lead reviewer re-ran the FBE-R00 tamper test and got the same result: the 19/20-shrunk curves were accepted, and the checker had no length or unit check.

**Status in this repository (fixed the same day):**
- The FBE-R00 checker now rejects curves that are not unit length up to rounding, with a regression test.
- Corrected wording for every round below is in [moser/AUDIT_NOTES.md](../../moser/AUDIT_NOTES.md).
- The two public-only test failures and the pytest collection artifacts are fixed.
- W17–W20 stay conditional: their parent gates need the private Git history.

## Bottom line
- **Exact reproduction.** All 31 rounds regenerate REFERENCE_REPLAY.json and LOCAL_SMOKE_SUMMARY.json byte-for-byte, and every shipped receipt is accepted by its verifier.
- **Receipt chain.** The receipt-digest chain is unbroken from W6 to W20.
- **Parent gates.** The W13/W14/W15/W20 gates pass once the private-Git ancestry call is stubbed. All 5 pinned parents are ancestors of `3e0255d` in the private repo.
- **Independent checks.**
  - The W3 bridge, the W14/W15 exclusions and the W17 bound were re-derived by hand.
  - 1,089 paths reproduced as 677 liftable / 412 not / 0 borderline.
  - A Monte Carlo run of 20,000 random curves found 0 escapes from the W15 and W20 containers.
- **What the W-line is.** It demonstrates certificate machinery and is not progress on the problem. Its best container is W20 at ≈2.72, which is worse than the radius-½ disk (≈0.785) and Keller (0.2463).
- **Tests.** 2,408 passed, 2 failed, 3 errors.
  - The 2 failures exist only in the public edition: they assert files the public edition excluded (a paper .md and a parents .zip).
  - The 3 errors are pytest collection artifacts.
- **Manifests.** No SHA-256 manifest covers the Moser round files; integrity rests on receipt digests.

## Verdicts
| Round | Verdict | Demo? |
|---|---|---|
| W0, W1, W2 | PASS | no |
| W3 | PASS | **yes** (finite-to-continuum bridge) |
| W4–W13 | PASS (the bridge lemma is checked by hand, not by machine) | no |
| W14, W15 | PASS | as part of W16 |
| W16 (677 witnesses; complete 1,089-path classification) | PASS | **yes** |
| W17, W18, W20 | CONDITIONAL PASS: the verifiers don't replay W15, and the gates need private Git history | no |
| W19 | PASS | no |
| KT-R01 | PASS (wording nit) | maybe |
| ADS-R02 | PASS | no |
| ADS-R03 | CONDITIONAL PASS: both bounds are weaker than the literature | yes, with framing |
| ADS-R04 | CONDITIONAL PASS: universality is via Panraksa–Wichiramala; 0.26173 is a fit for 12 curves | no |
| SNAIL-R01 | CONDITIONAL PASS: exact only for the 1/100-grid outer cover | maybe |
| **FBE-R00** | **FAIL as a certificate** | no |
| FBE-R01 | CONDITIONAL PASS (wording) | no |
| FBE-R02/R03/R04 | PASS for the exclusions; the area wording is conditional | **yes** |

## Findings, most severe first
1. **FBE-R00's checker proves nothing.**
   - It only checks that a hull contains its own points. It never checks unit length or congruence with the named curves.
   - Tamper test: curves shrunk by 19/20 were accepted with area 0.2278, below the 0.2322 lower bound.
   - The "KKT residual 0" is a floating-point least-squares value.
2. **Finite-suite areas are compared with universal-cover constants** (ADS-R04, FBE-R01–R04, SNAIL). Keller's cover (0.2463) already beats every one of these suites, and none of them mentions Keller or the 0.2322 lower bound.
3. **W-line "area descent" headlines omit the baseline.** The model's error margin is about 0.43–0.5, so the best result (≈2.72) is still above the trivial disk.
4. **SNAIL's exclusion is exact only against the 1/100-grid cover.** That the grid contains K was computed with Shapely floats.
5. **ADS-R03's 0.219 < α ≤ 0.58** is correct, but classical and weaker than the literature.
6. **W17–W20 are conditional, and their gates can't pass in the public repo** without a non-Git provenance path.
7. **Low-severity checker gaps.**
   - The FBE UNSAT checkers don't check that the target hull equals the parent's hull; the shipped data does match.
   - The hull-contains checks are self-referential.
   - The manifest verifier overwrites its own hash.
8. **Wording nits.**
   - KT-R01: "|U_δ|→0 certified" rests on 3 values of δ.
   - "Locked equilibrium" is not a proven optimum.
   - W8's "descent" is about 3·10⁻⁶.

## Wording that must not go public, and replacements
- **FBE-R00, "exact snapshot certified / 7 exactly locked pillars"** → "Floating-point exploration. The rounded snapshot is not checked to be unit-length curves, and the residuals are floating-point values."
- **"≈0.257 / 0.2617 < π/12 < 11/42", "tightening β(F21)"** → "These N specific curves fit in a polygon of area ≈X. This is not a universal cover; Keller's cover (0.2463) already does better for these curves."
- **ADS-R03, "unconditional two-sided pinch"** → "An exact elementary re-derivation of a classical-type lower bound (≈0.219) and a simple 1 × 0.58 rectangle cover, both weaker than the published ≈0.2322 ≤ α ≤ 0.2463."
- **ADS-R04, "W_rat universal below 11/42"** → "W_rat contains Wetzel's 30° sector, so it is universal by Panraksa–Wichiramala."
- **SNAIL** → "Proved exactly for a 1/100-grid outer approximation; that the grid contains the snail was computed in floating point."
- **W-line, "certified area improvement 2.7199"** → "In a deliberately coarse demonstration model, the certified container shrank from area 9 (W3) to ≈2.72 (W20). A radius-½ disk (≈0.785) is an elementary cover and the best known is ≈0.2463. The point is the certificate pipeline."
- **W17–W20, unqualified "certified"** → "Certified conditionally on the W15 placement certificate."
- **KT-R01, "|U_δ|→0 certified"** → "Union area measured to decrease at δ = 1/8, 1/16, 1/32."

## Demo candidates
1. FBE-R02/R03/R04 exact exclusion: this specific unit worm fits in this polygon under no rigid motion. About 110 lines of rational arithmetic, runs in seconds.
2. W14 + W15 + W16: an exact classification of 1,089 grid paths (412 impossible, 677 with witnesses).
3. W3 finite-net bridge with its two rejected negative controls.
4. ADS-R03 1 × 0.58 rectangle, with the "weaker than known" framing.
5. Optional: SNAIL grid exclusion.

Selected audit scripts are in [`scripts/`](scripts/); the full local logs are not published.
