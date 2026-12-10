# Audit notes (2026-12-10)

These notes correct how some rounds in this folder describe their results. They come from the independent audit in [../audits/2026-12-10/moser-line-audit.md](../audits/2026-12-10/moser-line-audit.md).

The rounds' own documents are left as they were written, because several are pinned by SHA-256 in the rounds' evidence ledgers. **Where a document and this file disagree, this file states what the evidence supports.**

Context for every number below:
- Best published bounds: about 0.2322 ≤ α ≤ 0.2463322372… (lower bound from the literature; upper bound from Keller, arXiv:2609.21968).
- An elementary universal cover, the radius-½ disk, has area π/4 ≈ 0.785.

## W-line (W0–W20)

- **Area descent.** The rounds work in a deliberately coarse demonstration model. The certified container shrank from area 9 (W3) to ≈2.72 (W20). These areas are far above the elementary disk, so the W-line is a demonstration of the certificate pipeline, **not** progress on the Moser constant.
- **W8.** Its "area descent" is a change of about 3·10⁻⁶.
- **W4–W13.** The bridge lemma is checked by hand, not by machine.
- **W17, W18, W20.** These are certified **conditionally on the W15 placement certificate**. Their stand-alone verifiers do not replay W15, and their parent gates need the private repository's Git history.

## FBE rounds

- **FBE-R00 is a floating-point exploration, not a certificate.**
  - The "locked pillars" and "KKT residual 0" are floating-point least-squares values.
  - Until 2026-12-10 its checker did not check curve length, and it accepted curves shrunk by 19/20.
  - The checker now requires every snapped curve to have length 1 up to the snap rounding. It still does not check that each snapped curve is congruent to the curve it is named after.
- **FBE-R01 to R04: "area ≈0.257 / 0.2617 < π/12 < 11/42", "tightening β(F21)".**
  - These are areas of polygons holding **N specific curves** (12–21). They are not universal covers.
  - Keller's universal cover (0.2463) already holds every one of these curve sets.
  - "Locked equilibrium" describes force balance of individual curves, not a proven optimum.
- **FBE-R02 to R04 exclusions do hold.** "This specific unit worm fits in this given polygon under no rotation, reflection or translation" is certified exactly. See `demos/` at the repository root.

## ADS rounds

- **ADS-R03, "unconditional two-sided pinch 0.219 < α ≤ 0.58".** Both proofs are correct. They are an exact elementary re-derivation of a classical-type lower bound (≈0.219) and a simple 1 × 0.58 rectangle cover. Both are weaker than the published bounds.
- **ADS-R04.** W_rat is universal because it contains Wetzel's 30° sector (Panraksa–Wichiramala). The value 0.26173 is a fit for 12 curves, not a universal-cover bound.

## SNAIL-R01

"No rigid motion fits it in the snail K" is proved exactly only for a **1/100-grid outer approximation** of each snail. That the grid contains the snail was computed in floating point and is not re-checked.

## KT-R01

"|U_δ| → 0 certified" rests on three values. Accurate wording: union area measured to decrease at δ = 1/8, 1/16 and 1/32.
