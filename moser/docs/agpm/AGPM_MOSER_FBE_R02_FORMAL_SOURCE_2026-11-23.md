# AGPM x Moser x Free-Boundary Locked-Worm Equilibrium R02 (`EML-AGPM-MOSER-FBE-R02`)

- **Date**: 2026-11-23
- **Parent Baseline**: `feat/agpm-moser-w20-sparse-reroute-execution` (`74c5257`), `FBE-R00` (`52e6856`), `FBE-R01` (`ddc0995`), `KT-R01`, `ADS-R02..R04`, `SNAIL-R01`
- **External Cross-Audit Absorbed**: `AGPM-MOSER-FBE-CROSS-AUDIT-R01` (archived verbatim under `research/AGPM_Moser_FBE_Cross_Audit_R01_20261123/`)
- **Schema**: `agpm-moser-fbe-r02-exact-rational-o2-farkas-and-17curve-kkt-v1`
- **Reference Replay Receipt**: `evidence/AGPM_MOSER_FBE_R02_REFERENCE_REPLAY.json`
- **Local Smoke & 8-Doc Dual-Hash Ledger**: `evidence/AGPM_MOSER_FBE_R02_LOCAL_SMOKE_SUMMARY.json`
- **Canonical `RECEIPT_SHA256`**: `b804df93028f7682d653bacf9646bd8a7800bd8da55e1d3602f34e7ad9729d77`

---

## 1. Summary of Cross-Audit Verification & Exact Rational Upgrade

`AGPM-MOSER-FBE-CROSS-AUDIT-R01` constructed an exact rational 4-segment unit-length adversarial worm `CrossAudit4_9_20` with segment lengths
$$(\ell_1,\ell_2,\ell_3,\ell_4) = \left(\frac{9}{20},\frac{1}{6},\frac{1}{24},\frac{41}{120}\right), \qquad \sum_{i=1}^4 \ell_i = 1,$$
and exact Cayley half-angle turns $(t_1,t_2,t_3) = (1, 1/4, 1/8)$, proving via 27 dyadic Farkas leaves across all 4 $O(2)$ Cayley charts that `CrossAudit4_9_20` cannot fit inside the pinned `FBE-R00` snapshot $K_{\mathrm{snap}}$ (nor inside $K_{\mathrm{snap}} + \frac{1}{3000}\overline{B}(0,1)$).

**`EML-AGPM-MOSER-FBE-R02`** achieves four pure-stdlib, zero-`float`, exact `fractions.Fraction` milestones inside AGPM:

1. **General-Purpose All-$O(2)$ Farkas-Cayley 1D `UNSAT` Engine & Isolated Checker**:
   - Eliminates translations $a \in \mathbb{R}^2$ via exact positive 3-facet Farkas combinations $\lambda_i n_i + \lambda_j n_j + \lambda_k n_k = (0,0)$ ($\lambda > 0$) and certifies strict positivity of the exact rational quadratic $P_{\mu,\sigma}(t)$ on a complete, overlap-free dyadic partition of $[-1,1]$ across all four $O(2)$ charts $(\mu,\sigma) \in \{\pm 1\}^2$.
   - Independently certifies **two** exact All-$O(2)$ `UNSAT` exclusions of `CrossAudit4_9_20`:
     - Against `FBE-R00` $K_{\mathrm{snap}}$ (11 vertices, $A = 50485813/200000000$): **27 leaves**, max depth 5, exact $L_1$-conservative thickness $\varepsilon_{\min} \approx 0.000457344 > 1/3000$.
     - Against `FBE-R01` $K_{\mathrm{fbe}}$ (9 vertices, $A \approx 0.252806$): **23 leaves**, max depth 5, exact $L_1$-conservative thickness $\varepsilon_{\min} \approx 0.000428369 > 1/3000$.
   - Direct check on the original `FBE-R00` floating-point hull (`emergent_vertices_float`) confirms its maximum Euclidean overhang outside $K_{\mathrm{snap}}$ is $0.000039991 < \sqrt{2}/20000 \ll 1/3000$, closing the rounding-bridge check cleanly.

2. **Enantiomer-Complete 17-Curve Exact Rational Suite ($\mathcal{G}_{17}$)**:
   - Adding only the left-handed `CrossAudit4_9_20` into an asymmetric hull allows the hull to bulge on one side while leaving its mirror reflection escaping ($+0.003695$ LP violation).
   - `FBE-R02` therefore incorporates **both chiral enantiomers** — `CrossAudit4_9_20` (turns $(1, 1/4, 1/8)$) and `CrossAudit4_9_20_Mirror` (turns $(-1, -1/4, -1/8)$) — into $\mathcal{G}_{15}$ to form a **17-curve pairwise $SE(2)$-noncongruent** unit-length suite $\mathcal{G}_{17}$.

3. **Emergent 12-Vertex Asymmetric Double-Chamfered Free-Boundary Hull $K_{\mathrm{fbe2}}$**:
   - Re-equilibrating all 17 curves via exact rational Cayley placements produces a 12-vertex counter-clockwise hull $K_{\mathrm{fbe2}}$ with exact rational shoelace area
     $$A(K_{\mathrm{fbe2}}) = \frac{121596105002089972485284429807207604344427713}{477083797576214982719814278652203757727500000} \approx 0.254873684,$$
     strictly satisfying
     $$\frac{219}{1000} < A(K_{\mathrm{fbe1}}) \approx 0.252806 < A(K_{\mathrm{fbe2}}) \approx 0.254874 < \frac{\pi}{12} \approx 0.261799 < \frac{11}{42} \approx 0.261905.$$
   - Both enantiomers carve explicit chamfered shoulders and flanks on $K_{\mathrm{fbe2}}$: `CrossAudit4_9_20` owns extreme vertices $h_1$ (lower-left flank) and $h_8$ (upper-right shoulder), while `CrossAudit4_9_20_Mirror` owns $h_5$ (lower-right flank) and $h_{11}$ (upper-left shoulder).
   - Spontaneous central asymmetry is proved in pure $\mathbb{Q}$-arithmetic: reflecting $h_0 = (-1/2, 0)$ through the exact vertex centroid strictly violates hull edge $e_6$.

4. **Three Exact `Fraction(0, 1)` KKT Pillars & Direct `KT-R01` Bridge**:
   - Using exact unnormalized outward edge normals $N_e = (h_{e+1,y}-h_{e,y},\ -(h_{e+1,x}-h_{e,x})) \in \mathbb{Q}^2$, `FBE-R02` certifies exact `Fraction(0, 1)` force-torque equilibrium ($\sum \tilde{\lambda}_c N_{e(c)} = (0,0)$, $\sum \tilde{\lambda}_c (p_c \times N_{e(c)}) = 0$, $\sum \tilde{\lambda}_c = 1$, $\tilde{\lambda}_c > 0$) on **3 locked structural pillars**: `UnitSeg` (2 verts / 4 pairs), `V_t1_3` (3 verts / 4 pairs), and `V_eq_97_56` (3 verts / 4 pairs).
   - Direct `KT-R01` bridge ($\delta = 1/16$, $\rho = 1/8$, 4 inner boxes/segment) certifies 37 occupied coarse boxes (coarse upper cover $37/64$) with peak simultaneous coarse multiplicity **15 out of 17 curves** in a single $\rho$-box.

---

## 2. Honest Stress-Test Disclosure on $K_{\mathrm{fbe2}}$ (Non-Universality Preserved)

In accordance with `GEMINI_CROSS_REVIEW_HANDOFF.md` item 5, an independent 120-trial random 4/5-segment numerical LP stress probe (120 angles $\times$ 2 mirrors) was run against the new 12-vertex $K_{\mathrm{fbe2}}$:
- 119 / 120 random test curves fit inside $K_{\mathrm{fbe2}}$;
- 1 / 120 (a 4-segment wide-arch curve with lengths $\approx [0.1162, 0.2871, 0.1356, 0.4611]$ and turn angles $\approx [0.9268, 0.0647, 0.1297]\ \text{rad}$) still shows a diagnostic numerical escape violation of $+0.003331$.

This confirms that while $K_{\mathrm{fbe2}}$ rigorously closes the `CrossAudit4_9_20` enantiomer pair and advances the free-boundary cutting-plane sequence monotonically ($0.252806 \to 0.254874$), **$K_{\mathrm{fbe2}}$ is NOT yet universal over all $\mathcal{W}_1$**.

---

## 3. Explicit Anti-Overclaim `GUARDS` & OPEN Boundaries

Enforced strictly `False` by `moser_fbe_r02_checker.py`:
- `all_W1_universality_of_K_fbe2_proved: False`
- `exact_moser_convex_constant_alpha_c_solved: False`
- `equality_shape_rigidity_unique_moser_cover_proved: False`
- `lean_coq_checked: False`
