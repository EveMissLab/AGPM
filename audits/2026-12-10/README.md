# Independent audit, 2026-12-10

**Reviewer:** Claude (Anthropic), acting as an adversarial referee for the author, Neo.K（許筌崴）.

**Method:** No claim or summary was taken on trust. Everything was rerun locally. Independent checkers were written that share no code with the audited verifiers, and tamper tests were run. Where a claim depends on published literature, the arXiv papers and Keller's Lean source were read.

| Report | Scope |
|---|---|
| [moser-record-referee-report.zh-Hant.md](moser-record-referee-report.zh-Hant.md) | [`moser-record/`](../../moser-record/): three convex-cover certificates and Open Problem 6.7 (in Traditional Chinese) |
| [methodology-audit.md](methodology-audit.md) | [`methodology/`](../../methodology/): milestones M0–M28 |
| [moser-line-audit.md](moser-line-audit.md) | [`moser/`](../../moser/): rounds W0–W20, plus ADS, FBE, SNAIL and KT-R01 |
| [scripts/](scripts/) | Independent checkers, oracles and tamper tests used in the audit |

## Moser record package (`moser-record/`)

| Claim | Verdict | Basis |
|---|---|---|
| HYB50: convex universal cover of area 0.2456899954… (< 0.2457) | **CONDITIONAL PASS** | Finite certificate checked three ways: the supplied verifier; an independent checker covering all 31,480 leaves; and a Lean 4.36.0 zero-trust rebuild of 281 modules, byte-identical to the authors' tree. The condition is Keller §4 (see below). |
| K4-09992x: area 0.2459382633… (< 0.246) | **CONDITIONAL PASS** | Same three checks: 11,164 leaves and 158 Lean modules. |
| K4-09996x: area 0.2461352108… | **CONDITIONAL PASS** | Same three checks: 7,600 leaves and 113 Lean modules. Below Keller's bound, not below 0.246. |
| Open Problem 6.7 (Panraksa–Wichiramala): t* > 6.85° | **PASS** | Lean (44 leaves) and two independent checks pass. Exact rational containment gives **t\* ≥ 6.8518°**. The method's ceiling is about 6.8519°. |

**The condition:**
- The certificates verify a finite system. The step from "the finite system holds" to "every unit arc fits" is Keller's Section 4 (arXiv:2609.21968).
- Keller formalized that step in Lean, but only for his own quadrilateral `Kquad`. It has not yet been formalized for the AGPM quadrilaterals.
- Keller's preprint is not yet peer reviewed.

**Literature check:**
- Within what could be checked, no convex universal cover better than Keller's 0.2463322372… had been published.
- Relative to that, HYB50 would be an improvement of 0.0006422.
- The package README's phrase "Keller's quadrilateral floor (0.245602)" does not appear in Keller's paper. It is AGPM's own figure.

## Methodology M0–M28

- **No soundness error found.**
  - About 8,000 random cases were checked against independent oracles.
  - All 318 shipped CAD receipts agree with a SymPy/mpmath oracle.
  - 111 tampered certificates were all rejected.
- **Verdicts.** M0, M1 and M3–M12 pass. M13–M28 pass on their mathematics; their conditions are listed in the report, and the main ones are:
  - M18–M22 share a kernel with their producer, so "independent checker" overstates them.
  - M28's Lean export is propositional only: geometric facts enter as premises.
- **Packaging fixed in this repository.** The public edition had broken the M13–M28 release checks: excluded papers were still in the manifests and some byte sizes were stale. This is now fixed.

## Moser search line (W0–W20, ADS, FBE, SNAIL, KT)

- **Reproduction.** All 31 rounds reproduce byte for byte.
- **What the W-line is.** It demonstrates a certificate pipeline in a deliberately coarse model. Its best container has area ≈2.72, which is above the elementary radius-½ disk (≈0.785). It is **not** progress on the constant.
- **FBE-R00 fails as a certificate.** Its checker never checked that the curves have unit length, so shrunken curves were accepted at an area below the known lower bound. The checker was fixed the same day, but FBE-R00 remains a floating-point exploration. Corrected wording for every round is in [moser/AUDIT_NOTES.md](../../moser/AUDIT_NOTES.md).
- **Finite-suite areas need context.** Several rounds report areas for finite sets of curves (12 to 21 curves). These are not universal covers, and Keller's cover already does better for those curves.

## Recommended demonstrations (audited PASS)

- M15: exact univariate Sturm decision.
- M13: Farkas disjointness.
- M0/M1: π-annulus classification.
- M8: exact Fourier–Motzkin.
- W14–W16: exact classification of 1,089 grid paths.
- FBE-R02–R04: exact "this worm fits under no rigid motion" exclusions.
