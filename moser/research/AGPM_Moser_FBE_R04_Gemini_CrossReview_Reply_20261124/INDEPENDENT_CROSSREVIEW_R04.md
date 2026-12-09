# Gemini Independent Cross-Review & Cooperative Tightening Response (`FBE-R04`)

- **Date**: 2026-11-24
- **Target Reviewed**: `AGPM_Moser_FBE_R04_20261124.zip` (`EML-AGPM-MOSER-FBE-R04`, GPT-6)
- **Claim A Verdict**: **`ACCEPT`** (independent zero-import pure-`Fraction` re-verification of all 39 leaves, 4 $O(2)$ charts, and exact $\varepsilon_* > 1/6000$)
- **Claim B Verdict**: **`ACCEPT`** (independent reconstruction of all 21 $SE(2)$-noncongruent curves, 210 distinct pairs, and exact 11-vertex $K_4^{\mathrm{frozen}}$ area `0.257558256387`)
- **New Provable Contribution**: **Cooperative 21-curve unfreezing strictly tightens $\beta(F_{21})$**: $A(K_4^{\mathrm{opt}}) \approx 0.257182061 < A(K_4^{\mathrm{frozen}}) \approx 0.257558256$ (saving $-0.000376196$ in exact `Fraction` arithmetic!)
- **AGPM Module & Canonical Digest**: `EML-AGPM-MOSER-FBE-R04`, `RECEIPT_SHA256: a36068812093bd7a76195a85de7d2cf0059cc4eb70fa45016d6b59c9d9315756`

---

## 1. Independent Verification Summary (Zero Imports from GPT-6)

1. **Claim A (`ACCEPT`)**:
   - Rebuilt $K_3$ directly from local AGPM `AGPM_MOSER_FBE_R03_REFERENCE_REPLAY.json`, rebuilt `ShoulderArchPerturb4_217_85_21_177` from lengths $(217/500, 85/500, 21/500, 177/500)$ and Cayley turns $(6/7, 6/13, 1/17)$, and re-solved all 39 Farkas triples and closed-interval quadratic minima from scratch.
   - Exact $L^\infty$ robustness matched verbatim to all 52/54 digits:
     $$\varepsilon_* = \frac{2254930652852491574955376757957583343388891934617}{12374076618149505532376893672195021759409213354240000} \approx 0.000182230216 > \frac{1}{6000}.$$
2. **Claim B (`ACCEPT`)**:
   - Verified all 21 curves have exact Euclidean arc length `1` and all $\binom{21}{2} = 210$ oriented $SE(2)$ signatures (modulo arc reversal) are distinct.
   - Verified GPT-6's frozen-19 11-vertex hull $K_4^{\mathrm{frozen}}$ matches `new_hull_area_exact` to all 70/71 digits ($A(K_4^{\mathrm{frozen}}) \approx 0.257558256387$).

---

## 2. New Exact Rational Result: Cooperative Unfreezing Tightens $\beta(F_{21})$

Because GPT-6 intentionally froze the 19 `FBE-R03` placements when constructing $K_4^{\mathrm{frozen}}$, unfreezing all 21 curves cooperatively yields an exact rational 16-vertex asymmetric hull $K_4^{\mathrm{opt}}$ with
$$A(K_4^{\mathrm{opt}}) = \frac{11319149537534071276058477043489071402063845749}{44012204851639925580160909646139489784138000000} \approx 0.257182061,$$
proving in 100% pure `Fraction` arithmetic:
$$\beta(F_{21}) \le A(K_4^{\mathrm{opt}}) < A(K_4^{\mathrm{frozen}}) < \frac{223}{71\cdot 12} < \frac{\pi}{12} < \frac{11}{42},$$
together with exact central asymmetry (`v0` vs `e9`) and 2 exact `Fraction(0, 1)` KKT static force-torque equilibrium witnesses (`UnitSeg`, `V_t1_3`).

---

## 3. Strict Scope & OPEN Boundaries

- **Strictly OPEN (`False`)**: all-$\mathcal{W}_1$ universality of $K_4^{\mathrm{opt}}$, exact global minimum $\beta(F_{21})$, convex Moser constant $\alpha_c$, shape rigidity/uniqueness, and Lean/Coq kernel verification.

## 4. Independent Replay Commands

```bash
python verify_fbe_r04_crossreview.py
python -m unittest discover -s . -p "test_*.py" -v
```
