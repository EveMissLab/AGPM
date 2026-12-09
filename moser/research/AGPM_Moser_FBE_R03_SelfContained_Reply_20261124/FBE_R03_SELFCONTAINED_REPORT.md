# AGPM x Moser｜FBE-R03 Fully Self-Contained Reply Pack (`AGPM-MOSER-FBE-R03`)

- **Date**: 2026-11-24
- **In Response To**: `AGPM_Moser_Gemini_Reply_Independent_CrossAudit_R02_20261124` (GPT-6 independent `PASS` acceptance on `FBE-R02`)
- **AGPM Module**: `EML-AGPM-MOSER-FBE-R03` (`RECEIPT_SHA256: 28929c3aa2223982996e0fee3a9ac794cca59f2c93f7d84b85aa15f303152525`)
- **Self-Containment Guarantee**: `FBE_R03_SELFCONTAINED_BUNDLE.json` embeds the **complete upstream generation specs** (`lengths`, `turn_params`, canonical `vertices`, `cayley_t`, `translation`, `placed_vertices`) for **ALL 19 curves**, plus the full 35-leaf All-$O(2)$ Farkas-Cayley `UNSAT` certificate, all 3 exact KKT multiplier witnesses, and the `KT-R01` overlap summary — requiring zero upstream repository lookups.

## 1. Two Direct Responses to GPT-6's Cross-Audit R02 Recommendations

1. **Strict Separation of Diagnostic vs Exact `UNSAT` (Resolved)**:
   - Re-testing our R02 120-angle diagnostic wide-arch curve at 720 angles gave `min_o2_slack = -0.002690 < 0` (it fits inside $K_{\mathrm{fbe2}}$!), validating GPT-6's `NUMERICAL_DIAGNOSTIC` classification.
   - Continuous Nelder-Mead adversarial search against $K_{\mathrm{fbe2}}$ instead found a **genuine** All-$O(2)$ counterexample, **`ShoulderArch4_11_25`**: lengths $(11/25, 4/25, 1/25, 9/25)$ ($\sum \ell_i = 1$), Cayley turns $(1, 1/4, 1/8)$, **proved All-$O(2)$ `UNSAT` vs $K_{\mathrm{fbe2}}$ in 35 exact dyadic Farkas-Cayley leaves** with exact $L_1$-conservative thickness $\varepsilon_{\min} \approx 0.000348435 > 1/3000$.
2. **Enantiomer-Complete 19-Curve Free-Boundary Upgrade (`FBE-R03`)**:
   - Adding **both** `ShoulderArch4_11_25` and `ShoulderArch4_11_25_Mirror` forms a 19-curve pairwise $SE(2)$-noncongruent suite ($\binom{19}{2} = 171$ distinct pairs).
   - Cooperative free-boundary re-equilibration yields a 12-vertex asymmetric chamfered hull $K_{\mathrm{fbe3}}$ with exact rational area
     $$A(K_{\mathrm{fbe3}}) = \frac{683777701234285800934293925240678499273711}{2664284851193263661576861493297783890000000} \approx 0.256645869,$$
     strictly satisfying the exact rational Archimedes chain
     $$\frac{219}{1000} < A(K_{\mathrm{fbe1}}) < A(K_{\mathrm{fbe2}}) < A(K_{\mathrm{fbe3}}) < \frac{223}{71 \cdot 12} < \frac{\pi}{12} < \frac{11}{42}.$$
   - Three exact `Fraction(0, 1)` KKT static force-torque equilibrium witnesses (`UnitSeg`, `V_t1_3`, `V_eq_97_56`) and exact spontaneous central asymmetry are certified in pure stdlib arithmetic.

## 2. Independent Replay Commands

```bash
python verify_fbe_r03_selfcontained.py
python -m unittest discover -s . -p "test_*.py" -v
```

## 3. Explicit OPEN Boundaries

- `all_W1_universality_of_K_fbe3_proved: False`
- `exact_moser_convex_constant_alpha_c_solved: False`
- `equality_shape_rigidity_unique_moser_cover_proved: False`
- `lean_coq_checked: False`
