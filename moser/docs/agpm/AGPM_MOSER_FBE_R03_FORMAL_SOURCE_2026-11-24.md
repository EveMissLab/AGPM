# AGPM x Moser x Free-Boundary Locked-Worm Equilibrium R03 (`EML-AGPM-MOSER-FBE-R03`)

- **Date**: 2026-11-24
- **Parent Baseline**: `feat/agpm-moser-w20-sparse-reroute-execution` (`74c5257`), `FBE-R00` (`52e6856`), `FBE-R01` (`ddc0995`), `FBE-R02` (`f6057e7`)
- **Cross-Audit R02 Archived**: `research/AGPM_Moser_Gemini_Reply_CrossAudit_R02_20261124/` (GPT-6 independent `PASS` acceptance on `FBE-R02`)
- **Schema**: `agpm-moser-fbe-r03-exact-rational-o2-farkas-and-19curve-kkt-v1`
- **Reference Replay Receipt**: `evidence/AGPM_MOSER_FBE_R03_REFERENCE_REPLAY.json`
- **Local Smoke & 9-Doc Dual-Hash Ledger**: `evidence/AGPM_MOSER_FBE_R03_LOCAL_SMOKE_SUMMARY.json`
- **Canonical `RECEIPT_SHA256`**: `28929c3aa2223982996e0fee3a9ac794cca59f2c93f7d84b85aa15f303152525`

---

## 1. Resolution of the R02 Diagnostic Signal & Discovery of Genuine Counterexample `ShoulderArch4_11_25`

Following GPT-6's Cross-Audit R02 (which independently accepted `FBE-R02` and emphasized keeping `NUMERICAL_DIAGNOSTIC` strictly separated from `ALL_SE2_UNSAT`):

1. **Discrete-Angle False-Positive Confirmation**: Re-testing the R02 120-angle diagnostic wide-arch worm (`[0.1162, 0.2871, 0.1356, 0.4611]`) at 720 angles yielded `min_o2_slack = -0.002690 < 0` — confirming it actually fits inside $K_{\mathrm{fbe2}}$ and directly validating GPT-6's warning against coarse angular grids.
2. **Inradius & Classical Curve Audit of $K_{\mathrm{fbe2}}$**: $K_{\mathrm{fbe2}}$ has incircle diameter $0.407823 > 1/\pi \approx 0.318310$ and minimum width $0.440811$; all regular perimeter-1 $N$-gons ($N \in \{6,8,10,12,16,20\}$), circular 8-segment broadworms ($90^\circ$–$300^\circ$), and hairpins fit comfortably inside $K_{\mathrm{fbe2}}$.
3. **Genuine All-$O(2)$ Counterexample Discovered**: Continuous Nelder-Mead adversarial maximization against $K_{\mathrm{fbe2}}$ discovered a perturbed shoulder-arch worm whose exact rational form is **`ShoulderArch4_11_25`**:
   $$(\ell_1,\ell_2,\ell_3,\ell_4) = \left(\frac{11}{25},\frac{4}{25},\frac{1}{25},\frac{9}{25}\right), \qquad \sum_{i=1}^4 \ell_i = 1, \qquad (t_1,t_2,t_3) = \left(1,\frac{1}{4},\frac{1}{8}\right).$$
4. **Exact 35-Leaf All-$O(2)$ Farkas-Cayley `UNSAT` Proof vs $K_{\mathrm{fbe2}}$**: Using 100% pure-stdlib `fractions.Fraction` arithmetic, `FBE-R03` certifies that `ShoulderArch4_11_25` cannot fit inside `FBE-R02`'s 12-vertex $K_{\mathrm{fbe2}}$ under any $O(2) \ltimes \mathbb{R}^2$ rigid motion (all 4 charts $(\mu,\sigma) \in \{\pm 1\}^2$, 35 gap-free overlap-free dyadic leaves, max depth 6) with exact $L_1$-conservative thickness
   $$\varepsilon_{\min} \approx 0.000348435 > \frac{1}{3000} \approx 0.000333333.$$

---

## 2. Enantiomer-Complete 19-Curve Free-Boundary Equilibrium $K_{\mathrm{fbe3}}$

Adding **both chiral enantiomers** — `ShoulderArch4_11_25` and `ShoulderArch4_11_25_Mirror` (turns $(-1, -1/4, -1/8)$) — to $\mathcal{G}_{17}$ forms the **19-curve pairwise $SE(2)$-noncongruent** suite $\mathcal{G}_{19}$ ($\binom{19}{2} = 171$ distinct pairs).

Exact rational Cayley placement produces a 12-vertex asymmetric chamfered free-boundary convex hull $K_{\mathrm{fbe3}}$ with exact rational shoelace area
$$A(K_{\mathrm{fbe3}}) = \frac{683777701234285800934293925240678499273711}{2664284851193263661576861493297783890000000} \approx 0.256645869,$$
strictly satisfying the pure-rational Archimedes chain ($223/71 < \pi \implies 223/852 < \pi/12$):
$$\frac{219}{1000} < A(K_{\mathrm{fbe1}}) \approx 0.252806 < A(K_{\mathrm{fbe2}}) \approx 0.254874 < A(K_{\mathrm{fbe3}}) \approx 0.256646 < \frac{223}{852} \approx 0.261737 < \frac{\pi}{12} < \frac{11}{42}.$$

- **Extreme-Vertex Ownership**: `ShoulderArch4_11_25` owns $h_1$ (lower-left flank) and $h_{11}$ (upper-left chamfered shoulder); `ShoulderArch4_11_25_Mirror` owns $h_3$ (lower floor) and $h_6$ (lower-right flank).
- **Exact Spontaneous Central Asymmetry**: Reflecting $h_0 = (-1/2, 0)$ through the exact vertex centroid strictly violates hull edge $e_6$.
- **Three Exact `Fraction(0, 1)` KKT Static Force-Torque Pillars**: `UnitSeg` (2 verts / 4 pairs), `V_t1_3` (3 verts / 4 pairs), and `V_eq_97_56` (3 verts / 4 pairs), each with strictly positive rational multipliers summing to `1/1` and exact net force `(0/1, 0/1)`, net torque `0/1`.
- **Direct `KT-R01` Bridge**: 37 occupied $\rho = 1/8$ coarse boxes (coarse upper cover $37/64$), peak simultaneous coarse multiplicity **17 out of 19 curves** in a single $\rho$-box.

---

## 3. Explicit Anti-Overclaim `GUARDS` & OPEN Boundaries

Enforced strictly `False` by `moser_fbe_r03_checker.py`:
- `all_W1_universality_of_K_fbe3_proved: False`
- `exact_moser_convex_constant_alpha_c_solved: False`
- `equality_shape_rigidity_unique_moser_cover_proved: False`
- `lean_coq_checked: False`
