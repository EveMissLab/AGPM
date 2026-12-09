# AGPM x Moser x Free-Boundary Locked-Worm Equilibrium R01 (`EML-AGPM-MOSER-FBE-R01`)

- **Date**: 2026-11-23
- **Parent Baseline**: `feat/agpm-moser-w20-sparse-reroute-execution` (`74c5257`), `FBE-R00` (`52e6856`), `KT-R01`, `ADS-R02`, `ADS-R03`, `ADS-R04`, `SNAIL-R01`
- **Schema**: `agpm-moser-fbe-r01-exact-rational-free-boundary-kkt-v1`
- **Reference Replay Receipt**: `evidence/AGPM_MOSER_FBE_R01_REFERENCE_REPLAY.json`
- **Local Smoke & Dual-Hash Ledger**: `evidence/AGPM_MOSER_FBE_R01_LOCAL_SMOKE_SUMMARY.json`
- **Canonical `RECEIPT_SHA256`**: `ed533c27da80410cee87f9d2ba1a307c22806a5656a13d5dfc79f640aa893460`

---

## 1. Purpose: Zero-Float Exact Rational Upgrade of `FBE-R00`

Whereas `FBE-R00` discovered the emergent 9-vertex asymmetric free-boundary equilibrium $K_{\mathrm{eq}}$ via a 7-round continuous evolutionary adversary cutting-plane loop (using `numpy`, `scipy`, and `shapely`), **`EML-AGPM-MOSER-FBE-R01`** promotes the free-boundary equilibrium geometry, its spontaneous central asymmetry, its KKT static force-torque equilibrium witnesses, and its `KT-R01` overlap bridge into a **100% pure Python stdlib, zero-`float`, exact `fractions.Fraction` AGPM module** with strict Prover/Checker isolation (`moser_fbe_r01_checker.py` never imports `moser_fbe_r01_core`, `moser_fbe_r01_prover`, or any third-party package, and never invokes `float()`).

---

## 2. Exact Mathematical Theorems Verified in $\mathbb{Q}$

### 2.1 Unified 15-Curve Exact Rational Unit-Length Suite ($\mathcal{G}_{15}$)

$\mathcal{G}_{15}$ consists of the 12 exact rational AGPM unit-length curves (`UnitSeg`, `V_t1_3`, `V_t1_2`, `V_t1`, `V_t2`, `U_t1_2`, `Z_t1_2`, `Arc4_t1_3`, `Spiral4_inward`, `ClosedOct_P1`, `V_eq_97_56`, `Broadworm4`) together with the 3 adversarial curves from `FBE-R00` (`ClosedTri345_P1`, `CombZigZag_8`, `DoubleHook_S`). Every curve is reconstructed via rational segment lengths $\sum_i \ell_i = 1$ and exact Cayley turns
$$R(t) = \frac{1}{1+t^2}\begin{pmatrix} 1-t^2 & -2t \\ 2t & 1-t^2 \end{pmatrix} \in SO(2) \cap \mathbb{Q}^{2 \times 2}, \qquad c^2 + s^2 = 1,$$
and verified pairwise $SE(2)$-noncongruent (modulo arc reversal).

### 2.2 Exact Rational Free-Boundary Convex Hull $K_{\mathrm{fbe}}$ Below $11/42$

Placing all 15 curves via exact Cayley rotations $t_j \in \mathbb{Q}$ and exact rational translations $\tau_j \in \mathbb{Q}^2$ yields an exact 9-vertex counter-clockwise convex hull $K_{\mathrm{fbe}} = \operatorname{conv}\left(\bigcup_{j=1}^{15} g_j \gamma_j\right)$ with exact rational shoelace area
$$A(K_{\mathrm{fbe}}) = \frac{15878231055723816501}{62808072891371210000} \approx 0.252805576,$$
which strictly satisfies
$$\frac{219}{1000} < A(K_{\mathrm{fbe}}) < \frac{\pi}{12} < \frac{11}{42},$$
with exact rational margin below the $11/42$ audit barrier:
$$\frac{11}{42} - A(K_{\mathrm{fbe}}) = \frac{12001548732341508479}{1318969530718795410000} \approx 0.009099186 > 0.$$
Every placed vertex of every curve in $\mathcal{G}_{15}$ satisfies the exact non-negative half-plane test $\operatorname{cross}(h_e, h_{e+1}, p) \ge 0$ for all 9 hull edges $e \in \{0,\dots,8\}$.

### 2.3 Exact Rational Spontaneous Central Asymmetry Witness

Let $c = \frac{1}{9}\sum_{i=0}^{8} h_i \in \mathbb{Q}^2$ be the exact vertex centroid of $K_{\mathrm{fbe}}$:
$$c = \left(\frac{1244744228480843849}{21741256000859265000},\; -\frac{6927923146914301}{1811771333404938750}\right).$$
Reflecting hull vertex $h_0 = (-1/2, 0)$ through $c$ yields $p_{\mathrm{ref}} = 2c - h_0 \in \mathbb{Q}^2$, which violates hull edge $e_4$ strictly:
$$\operatorname{cross}(h_4, h_5, 2c - h_0) = -\frac{82014815523473909381}{10870628000429632500000} < 0.$$
Therefore $K_{\mathrm{fbe}}$ is provably **strictly centrally asymmetric** in pure $\mathbb{Q}$-arithmetic.

### 2.4 Zero-Square-Root Exact KKT Static Force-Torque Equilibrium Theorem

For a counter-clockwise convex polygon $K_{\mathrm{fbe}}$ with vertices $h_0,\dots,h_8 \in \mathbb{Q}^2$, the unit outward normal to edge $e = (h_e, h_{e+1})$ is $n_e = N_e / \|d_e\|_2$, where $d_e = h_{e+1}-h_e$ and
$$N_e = (h_{e+1,y} - h_{e,y},\; -(h_{e+1,x} - h_{e,x})) \in \mathbb{Q}^2$$
is the **exact rational unnormalized outward normal**. Since $\|d_e\|_2 > 0$, rescaling positive KKT contact multipliers via $\tilde{\lambda}_c = \lambda_c / \|d_{e(c)}\|_2 > 0$ (and normalizing $\sum_c \tilde{\lambda}_c = 1$) shows that static $SE(2)$ force-torque equilibrium is equivalent to the **purely rational** linear system:
$$\sum_{c} \tilde{\lambda}_c N_{e(c)} = (0, 0), \qquad \sum_{c} \tilde{\lambda}_c (p_c \times N_{e(c)}) = 0, \qquad \tilde{\lambda}_c \in \mathbb{Q}_{>0}, \quad \sum_c \tilde{\lambda}_c = 1,$$
together with exact edge-incidence $\operatorname{cross}(h_{e(c)}, h_{e(c)+1}, p_c) = 0$.

`FBE-R01` certifies **exact `Fraction(0, 1)` residual** KKT static force-torque locking certificates on two locked structural pillars:
1. **`UnitSeg`** (2 boundary vertices, 4 active edge-vertex pairs on edges $e_0, e_8, e_5, e_6$): $\sum \tilde{\lambda}_c = 1/1$, net force $= (0/1, 0/1)$, net torque $= 0/1$.
2. **`V_eq_97_56`** (3 boundary vertices, 4 active edge-vertex pairs on edges $e_0, e_1, e_4, e_7$): $\sum \tilde{\lambda}_c = 1/1$, net force $= (0/1, 0/1)$, net torque $= 0/1$.

### 2.5 Direct `KT-R01` Overlap & Multiscale Clustering Bridge at Exact `FBE-R01` Placements

Evaluating the exact `KT-R01` inner-box $\delta$-thickening ($\delta = 1/16$, half-side $h = 3/68$ satisfying $2h^2 \le \delta^2$, 4 samples/segment, coarse scale $\rho = 1/8$) directly at the 15 exact `FBE-R01` placements yields:
- Exact union area $U \approx 0.336288$, sum of individual areas $S \approx 1.224176$, exact double-counted excess $E = S - U \approx 0.887888$,
- Exact Cauchy-Schwarz lower bound $S^2 / Q \approx 0.267721 \le U$,
- 36 occupied $\rho$-boxes (coarse upper cover $9/16$) with peak coarse multiplicity **13 out of 15 curves** simultaneously sharing single coarse cells `[-3, -1]` and `[1, 0]`.

---

## 3. Verification Artifacts & Reproducibility

- Core / Prover / Isolated Checker:
  - `src/eml_t2a/agpm/moser_fbe_r01_core.py`
  - `src/eml_t2a/agpm/moser_fbe_r01_prover.py`
  - `src/eml_t2a/agpm/moser_fbe_r01_checker.py`
- Runners & Tests:
  - `scripts/run_agpm_moser_fbe_r01.py`
  - `scripts/verify_agpm_moser_fbe_r01.py`
  - `tests/test_moser_agpm_fbe_r01_core.py`
  - `tests/test_moser_agpm_fbe_r01_integration.py`

---

## 4. Explicit Anti-Overclaim `GUARDS` & OPEN Boundaries

The following flags are enforced strictly `False` by `moser_fbe_r01_checker.py`:
- `all_W1_universality_of_K_fbe_proved: False` — $K_{\mathrm{fbe}}$ covers the certified 15-curve exact suite $\mathcal{G}_{15}$, NOT all unit-length curves $\mathcal{W}_1$.
- `exact_moser_convex_constant_alpha_c_solved: False` — the exact Moser convex worm constant $\alpha_c$ remains OPEN.
- `equality_shape_rigidity_unique_moser_cover_proved: False` — uniqueness/rigidity of the optimal Moser cover remains OPEN.
- `lean_coq_checked: False` — verification is pure Python stdlib exact `Fraction` arithmetic, not yet exported to Lean 4 or Rocq/Coq.
