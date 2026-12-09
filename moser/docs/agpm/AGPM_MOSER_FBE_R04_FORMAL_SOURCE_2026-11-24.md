# AGPM x Moser x Free-Boundary Locked-Worm Equilibrium R04 (`EML-AGPM-MOSER-FBE-R04`)

- **Date**: 2026-11-24
- **Parent Baseline**: `feat/agpm-moser-w20-sparse-reroute-execution` (`74c5257`), `FBE-R00` (`52e6856`), `FBE-R01` (`ddc0995`), `FBE-R02` (`f6057e7`), `FBE-R03` (`4826c0e`)
- **External Cross-Audit Absorbed**: `AGPM_Moser_FBE_R04_20261124` (archived verbatim under `research/AGPM_Moser_FBE_R04_20261124/`)
- **Schema**: `agpm-moser-fbe-r04-exact-rational-o2-farkas-and-21curve-kkt-v1`
- **Reference Replay Receipt**: `evidence/AGPM_MOSER_FBE_R04_REFERENCE_REPLAY.json`
- **Local Smoke & 10-Doc Dual-Hash Ledger**: `evidence/AGPM_MOSER_FBE_R04_LOCAL_SMOKE_SUMMARY.json`
- **Canonical `RECEIPT_SHA256`**: `a36068812093bd7a76195a85de7d2cf0059cc4eb70fa45016d6b59c9d9315756`

---

## 1. Independent Verification of GPT-6 Claims A & B (`ACCEPT` / `ACCEPT`)

1. **Claim A — 39-Leaf All-$O(2)$ Farkas-Cayley `UNSAT` vs `FBE-R03` $K_3$ (`ACCEPT`)**:
   - The 4-segment exact rational worm $\eta =$ `ShoulderArchPerturb4_217_85_21_177`, defined by
     $$(\ell_1,\ell_2,\ell_3,\ell_4) = \left(\frac{217}{500},\frac{85}{500},\frac{21}{500},\frac{177}{500}\right), \qquad \sum_{i=1}^4 \ell_i = 1, \qquad (t_1,t_2,t_3) = \left(\frac{6}{7},\frac{6}{13},\frac{1}{17}\right),$$
     is certified All-$O(2)$ `UNSAT` against `FBE-R03`'s 12-vertex $K_3$ across all 4 $O(2)$ Cayley charts (39 gap-free, overlap-free dyadic leaves, max depth 7) with exact $L^\infty$ robustness
     $$\varepsilon_* = \frac{2254930652852491574955376757957583343388891934617}{12374076618149505532376893672195021759409213354240000} \approx 0.000182230216 > \frac{1}{6000}.$$
2. **Claim B — 21-Curve Enantiomer-Complete Suite & GPT-6 Frozen-19 Reference $K_4^{\mathrm{frozen}}$ (`ACCEPT`)**:
   - Adding both $\eta$ and its mirror $\eta^-$ (`ShoulderArchPerturb4_217_85_21_177_Mirror`) forms a **21-curve pairwise $SE(2)$-noncongruent** exact rational suite $\mathcal{G}_{21}$ ($\binom{21}{2} = 210$ distinct pairs, 3 chiral enantiomer pairs).
   - Keeping the 19 `FBE-R03` placements frozen yields GPT-6's 11-vertex reference hull $K_4^{\mathrm{frozen}}$ with exact rational area $A(K_4^{\mathrm{frozen}}) \approx 0.257558256387$.

---

## 2. Cooperative 21-Curve Unfreezing: Strictly Tightening $\beta(F_{21})$ Below $A(K_4^{\mathrm{frozen}})$

Unfreezing all 21 curves (except the gauge `UnitSeg` on $[-1/2,1/2]\times\{0\}$) and cooperatively re-equilibrating produces a 16-vertex asymmetric chamfered free-boundary convex hull $K_4^{\mathrm{opt}}$ with exact rational shoelace area
$$A(K_4^{\mathrm{opt}}) = \frac{11319149537534071276058477043489071402063845749}{44012204851639925580160909646139489784138000000} \approx 0.257182061,$$
strictly tightening the finite-suite capacity upper bound $\beta(F_{21}) \le A(K_4^{\mathrm{opt}}) < A(K_4^{\mathrm{frozen}})$ by $-0.000376196$ and satisfying the exact rational Archimedes chain:
$$\frac{219}{1000} < A(K_3) \approx 0.256646 < A(K_4^{\mathrm{opt}}) \approx 0.257182 < A(K_4^{\mathrm{frozen}}) \approx 0.257558 < \frac{223}{71\cdot 12} \approx 0.261737 < \frac{\pi}{12} < \frac{11}{42}.$$

- **Exact Spontaneous Central Asymmetry**: Reflecting $h_0 = (-1/2, 0)$ through the exact vertex centroid strictly violates hull edge $e_9$.
- **Exact `Fraction(0, 1)` KKT Static Force-Torque Pillars**: `UnitSeg` (2 verts / 4 pairs) and `V_t1_3` (3 verts / 4 pairs), each with exact `0/1` net force and torque.
- **Direct `KT-R01` Bridge**: 37 occupied $\rho = 1/8$ coarse boxes (coarse upper cover $37/64$), peak simultaneous coarse multiplicity **19 out of 21 curves** in a single $\rho$-box.

---

## 3. Explicit Anti-Overclaim `GUARDS` & OPEN Boundaries

Enforced strictly `False` by `moser_fbe_r04_checker.py`:
- `all_W1_universality_of_K_fbe4_proved: False`
- `exact_beta_F21_global_minimum_proved: False`
- `exact_moser_convex_constant_alpha_c_solved: False`
- `equality_shape_rigidity_unique_moser_cover_proved: False`
- `lean_coq_checked: False`
