# AGPM demonstrations

Six small, runnable demonstrations. Each one shows a single result that passed the
independent audit of 2026-12-10 ([`audits/2026-12-10/`](../audits/2026-12-10/README.md)).
Each demo:

- runs the repository's own **producer** to build a certificate;
- runs the milestone's own **independent checker** on it;
- prints the statement in plain words, the key exact output and the checker's verdict;
- runs a **negative control**: a tampered certificate or a false statement. The checker must
  reject it, or the producer must fail to prove it.

Requirements: Python 3.10 or newer, standard library only, no `pip install`. Run every command
from the repository root.

```bash
python demos/run_demos.py                  # all six demos, about 3 seconds
python demos/run_demos.py m15_sqrt2        # one demo
python demos/run_demos.py --list           # demo names
python demos/run_demos.py --json out.json  # also write machine-readable results
```

The exit code is 0 only if every selected demo behaves as expected. That means the main
certificate is accepted and every negative control is rejected (or left unproved). The script
puts each milestone's own `src` folder on `sys.path` by itself, so you don't need to set
`PYTHONPATH`. It writes no `__pycache__` folders into the clone. On a Windows console, set
`PYTHONIOENCODING=utf-8` if you see encoding errors. The console output is plain ASCII.

| Demo | Milestone | Result shown | Runtime |
|---|---|---|---|
| [`m15_sqrt2`](#m15_sqrt2) | M15 | ∃x∈[0,2]: x²−2=0, with an exact isolating interval | < 0.1 s |
| [`m13_farkas`](#m13_farkas) | M13 | Farkas multipliers prove a polyhedron misses a target | < 0.1 s |
| [`m0_pi_annulus`](#m0_pi_annulus) | M0, M1 | Rational π enclosure; EMPTY / FULL / UNKNOWN box classification | < 0.1 s |
| [`m8_fourier_motzkin`](#m8_fourier_motzkin) | M8 | Exact ∀x∃y (ALL_SOME) and ¬∃(x,y) (NO_PAIR) via Fourier–Motzkin | ~0.1 s |
| [`w16_paths`](#w16_paths) | Moser W14–W16 | All 1,089 grid paths: 412 impossible, 677 with witnesses | ~2.4 s |
| [`fbe_exclusion`](#fbe_exclusion) | Moser FBE-R02 | One unit worm fits in one given polygon under no rigid motion | ~0.15 s |

`demo_output.json` holds the results of one real run, produced by
`python demos/run_demos.py --json demos/demo_output.json`. Its fields per demo are `name`,
`statement`, `formula`, `key_values`, `verdict`, `negative_controls`, `negative_control_verdict`,
`scope`, `ok` and `command`. The website build reads this file.

Files:

```text
demos/
  run_demos.py                          the runner (pure standard library)
  demo_output.json                      results of one real run
  inputs/m15_sqrt2_in_0_2.json          M15 source: exists x in [0,2], x^2 - 2 = 0
  inputs/m15_sqrt2_in_0_1_false.json    M15 source for the false control (domain [0,1])
  inputs/m1_pi_annulus.json             M0/M1 annulus, boxes and the tampering control
  inputs/m8_fourier_motzkin.json        M8 cases (same data as cases 11 and 21 of run_agpm_m8.py)
```

The other demos read existing repository files directly:
- the M13 fixtures in `methodology/AGPM_M13_Geometric_Proof_Gateway_2026-11-15/M13_DELTA_ONLY/fixtures/`;
- `moser/examples/agpm_moser_w16_closed_fibers.json`;
- the worm, leaf table and polygon built into `moser/src/eml_t2a/agpm/moser_fbe_r02_core.py`.

---

## m15_sqrt2

**What it shows.** Statement: *there is a real x with 0 ≤ x ≤ 2 and x² − 2 = 0.*

M15 multiplies the equation with the domain endpoints and makes the product square-free. It
isolates every real root with Sturm sequences, using exact rational arithmetic, and records the
sign of each polynomial on every cell of the real line. The decisive cell is the root in
[45/32, 815/576], which contains √2 because (45/32)² ≤ 2 ≤ (815/576)². The independent checker
(`agpm_m15.independent_checker`) recomputes the receipt without importing the producer.

There are two controls:
- **False statement.** The same equation on [0, 1] gives `truth=false`, and the checker accepts
  that answer.
- **Tampered receipt.** The decisive root interval is moved to [3/2, 2], and the checker rejects
  the receipt.

**What it does NOT show.** It handles one variable, polynomials with rational coefficients and
one quantifier over an interval. It is not multivariate quantifier elimination and not a
Lean/Coq proof.

**Command.** `python demos/run_demos.py m15_sqrt2`

The equivalent milestone CLI, run from
`methodology/AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15/M15_DELTA_ONLY`:

```bash
PYTHONPATH=src python scripts/m15_cli.py prove ../../../demos/inputs/m15_sqrt2_in_0_2.json --out R.json
PYTHONPATH=src python scripts/m15_cli.py verify R.json
```

**Expected output (excerpt).**

```text
Statement : There is a real x with 0 <= x <= 2 and x^2 - 2 = 0.
Key output:
  - truth: true
  - decisive_root_interval: [45/32, 815/576]
  - decisive_root_interval_decimal: [1.406250, 1.414931]
  - interval_brackets_sqrt2: (45/32)^2 = 2025/1024 <= 2 <= 664225/331776 = (815/576)^2
  - roots_isolated: 4 (all real roots of the square-free product of x^2 - 2 and the domain endpoints, x(x - 2)(x^2 - 2))
  - sign_cells_checked: 9
Checker   : ACCEPTED {"cells": 9, "decisive_cell_index": 5, "quantifier": "EXISTS", "roots": 4, "truth": true}
Negative control: False statement: same equation on [0, 1] (sqrt(2) > 1).
  expected: producer answers truth=false and the checker accepts that answer
  observed: truth=false, checker ACCEPTED
Negative control: Tampered receipt: decisive root interval replaced by [3/2, 2].
  expected: checker rejects
  observed: REJECTED  [ValueError: NONSTRICT_OR_ROOT_BOUNDARY]
Result    : PASS (0.05 s)
```

---

## m13_farkas

**What it shows.** Statement: *no point (x1, x2) of the half-plane x1 ≥ 1 is sent by the linear
map (x1, x2) ↦ x1 into the target y ≤ 0.* The same holds for the two-stage map
(x1, x2) ↦ x1 ↦ 2·x1.

The certificate is a list of non-negative Farkas multipliers. They combine the source
inequality and the pulled-back target inequality into `0 ≤ −1` (or `0 ≤ −2`), which is
impossible. The producer-free checker (`agpm_m13.independent_checker`) recomputes the
combination in exact rationals. It also checks the source's SHA-256 provenance and the scope
guards.

There are two controls:
- **Tampered certificate.** The multistage multipliers are changed from (2, 1) to (1, 1), and
  the checker rejects them.
- **False statement.** A disjointness certificate is offered for `global_witness.json`, whose
  source does reach its target. The checker rejects it.

**What it does NOT show.** It covers rational linear inequalities and rational linear maps only.
The multipliers come with the fixtures (see `scripts/generate_fixtures.py`); the producer
packages them and does not search for them. It is not a general geometry theorem prover.

**Command.** `python demos/run_demos.py m13_farkas`

**Expected output (excerpt).**

```text
Key output:
  - global_exclusion.rows: -x1 <= -1 ; x1 <= 0
  - global_exclusion.multipliers: 1, 1
  - global_exclusion.combination: 0 <= -1   (impossible)
  - multistage_exclusion.rows: -x1 <= -1 ; 2*x1 <= 0
  - multistage_exclusion.multipliers: 2, 1
  - multistage_exclusion.combination: 0 <= -2   (impossible)
Checker   : ACCEPTED_IN_DECLARED_SCOPE / ACCEPTED_IN_DECLARED_SCOPE (EXACT_RATIONAL_CHECK_PASS)
Negative control: Tampered certificate: multistage multipliers changed from (2, 1) to (1, 1).
  expected: checker rejects
  observed: REJECTED  [FARKAS_NO_CONTRADICTION]
Negative control: False statement: a disjointness certificate (multipliers 1, 1, 1) for global_witness.json, whose source does reach the target (witness point (1, 0)).
  expected: checker rejects
  observed: REJECTED  [FARKAS_NO_CONTRADICTION]
Result    : PASS (0.02 s)
```

---

## m0_pi_annulus

**What it shows.**

1. **The π enclosure (M0).** `certified_pi(12)` gives an exact rational interval containing π.
   It comes from Machin's formula π = 16·atan(1/5) − 4·atan(1/239), with alternating-series
   remainder bounds. The interval is narrower than 10⁻¹⁷. The M1 checker recomputes the same
   bounds with its own arithmetic (`m1_checker._pi_bounds`), and the two agree exactly.
2. **The box classification (M1).** Three boxes are classified against the annulus
   π ≤ |p| < 2π, and the checker rechecks each certificate:
   - [4,5)×[0,1) lies entirely inside the annulus: **FULL_PROVED**.
   - [0,1)×[0,1) lies entirely in the hole: **EMPTY_PROVED**.
   - [3,4)×[0,1) straddles the circle |p| = π: **UNKNOWN**. The checker marks this
     `UNRESOLVED_ONLY`, which means no claim is made.

**Control.** The accepted FULL certificate is kept, and only its box is changed to the
straddling box. The checker rejects it.

**What it does NOT show.** M1 works in a restricted formula language: coordinate bands,
rational affine inequalities, π-annuli, and AND/OR/NOT over rational boxes. Outside that
language, or when the rules do not decide a box, the answer is UNKNOWN. UNKNOWN means "not
proved either way" and is not a theorem. This is not a statement about any conjecture.

**Command.** `python demos/run_demos.py m0_pi_annulus`

**Expected output (excerpt).**

```text
Key output:
  - pi_lower_decimal: 3.14159265358979323639
  - pi_upper_decimal: 3.14159265358979323854
  - pi_enclosure_width: < 10^-17
  - pi_lower_exact_size: 84-digit numerator / 83-digit denominator
  - producer_and_checker_pi_bounds_identical: true
  - box [4,5) x [0,1): FULL_PROVED  (checker: ACCEPTED_FULL_PROVED)
  - box [0,1) x [0,1): EMPTY_PROVED  (checker: ACCEPTED_EMPTY_PROVED)
  - box [3,4) x [0,1): UNKNOWN  (checker: UNRESOLVED_ONLY)
Checker   : box_inside_annulus: ACCEPTED_FULL_PROVED; box_inside_hole: ACCEPTED_EMPTY_PROVED; box_straddles_r_pi: UNRESOLVED_ONLY
Negative control: Take the accepted FULL certificate for [4,5)x[0,1) and change only its box to [3,4)x[0,1), which straddles the circle r = pi.
  expected: checker rejects
  observed: REJECTED  [proof tree fails mathematical rule]
Result    : PASS (0.04 s)
```

---

## m8_fourier_motzkin

**What it shows.** Exact Fourier–Motzkin elimination of one continuous real variable y. The
base box is B = [1,2)×[1,2). Every x in B satisfies the side condition G(x): 0 ≤ x1 < 4, and x
lies in the quarter-disc sector of radius π. M5 certifies this side condition.

1. **ALL_SOME:** *for every x in B there is a real y in [0,2) with x1 − 1 ≤ y < x1 − 1/2.*
2. **NO_PAIR:** *there is no x in B and no real y in [0,2) with y ≥ x1 − 1, y ≥ 2 − x1 and
   y < 1/2.* The proof splits B at x1 = 3/2. On each half, one projected row fails everywhere.

The checker (`m8_checker`) re-derives the projection P(x) from the source. P(x) is the exact
condition "∃y" expressed on x alone. The checker then checks the proof against it.

**Control.** The NO_PAIR statement is made false by relaxing y < 1/2 to y ≤ 1/2; then
x1 = 3/2, y = 1/2 is a pair. The producer, run honestly, returns UNKNOWN. When the old NO_PAIR
proof is transplanted onto the false statement, the checker rejects it.

**What it does NOT show.** It eliminates one real variable over a half-open rational interval,
with rational affine constraints, over a rational half-open base box of 2 to 5 dimensions. It
does no nonlinear elimination and handles no unbounded fibers. It is not general quantifier
elimination. When the bounded proof search does not close, the answer is UNKNOWN.

**Command.** `python demos/run_demos.py m8_fourier_motzkin`

**Expected output (excerpt).**

```text
Key output:
  - ALL_SOME.constraints: x1 - y - 1 <= 0 ; -x1 + y + 1/2 < 0
  - ALL_SOME.exact_projection_P(x): [0] -2 < 0 ; [1] -x1 + 1/2 < 0 ; [2] x1 - 3 < 0 ; [3] -1/2 < 0
  - ALL_SOME.verdict: ACCEPTED_M8_ALL_BASE_SOME_REAL_FIBER_PROVED
  - NO_PAIR.constraints: x1 - y - 1 <= 0 ; -x1 - y + 2 <= 0 ; y - 1/2 < 0
  - NO_PAIR.exact_projection_P(x): [0] -2 < 0 ; [1] -1/2 < 0 ; [2] x1 - 3 < 0 ; [3] x1 - 3/2 < 0 ; [4] -x1 < 0 ; [5] -x1 + 3/2 < 0
  - NO_PAIR.proof: split x1 at 3/2: left FM_ROW_FALSE(row 5), right FM_ROW_FALSE(row 3)
  - NO_PAIR.verdict: ACCEPTED_M8_ALL_BASE_NO_REAL_FIBER_PROVED
Checker   : ACCEPTED_M8_ALL_BASE_SOME_REAL_FIBER_PROVED / ACCEPTED_M8_ALL_BASE_NO_REAL_FIBER_PROVED
Negative control: Make the NO_PAIR statement false by relaxing y < 1/2 to y <= 1/2 (then x1 = 3/2, y = 1/2 is a pair), regenerate the projection honestly, and transplant the old NO_PAIR proof onto it.
  expected: producer returns UNKNOWN; transplanted proof is rejected by the checker
  observed: producer UNKNOWN (checker UNRESOLVED_ONLY); transplanted proof: REJECTED  [M8 proof not justified by source geometry and FM projection]
Result    : PASS (0.10 s)
```

---

## w16_paths

**What it shows.** This is a deliberately coarse demonstration model:
- A curve of length 1 starts at (0,0) and is sampled at arc length 1/2 and at arc length 1.
- Each sample is rounded to the grid (1/4)ℤ². The rounding squares are closed, with
  half-width 1/8, so a boundary tie may round either way.
- The W3 dictionary lists 1,089 possible grid paths (0,0) → g1 → g2.

The demo classifies every one of them, exactly:

- **364 are impossible by a pairwise-distance argument (W14).** Two samples a given arc length
  apart cannot lie in rounding squares that are farther apart than that.
- **48 are impossible by an exact quadratic minimum (W15).** Over the two rounding squares,
  |z(1/2)|²/4 + |z(1) − z(1/2)|² is always greater than 5/16. Genuine samples give at most
  1/16 + 1/4 = 5/16.
- **677 can arise (W16).** Each has explicit rational samples z(1/2), z(1) on the 1/128 grid,
  inside their rounding squares, with |z(1/2)| ≤ 1/2 and |z(1) − z(1/2)| ≤ 1/2.

The producer runs the full classification; it is fast enough (about 2.4 s), so no shipped
receipt is used. The producer-free checker (`moser_w16_checker`) re-enumerates the 1,089 paths,
recomputes both exclusion tests and rechecks all 677 witnesses.

**Control.** One witness sample is moved 1/128 outside its rounding square. The checker rejects
the certificate.

**What it does NOT show.**
- This is **not progress on the Moser constant**, and it makes no area claim. The model is
  deliberately coarse: grid step 1/4, two samples.
- 160 of the 677 witnesses use a point on a rounding-square boundary. The classification is
  therefore complete only under set-valued (closed) rounding, not for every deterministic
  tie-break rule.
- The step "these samples come from a real unit-length curve" is a two-leg detour lemma
  (W16 formal source). The checker checks the sample distances, not the lemma.

**Command.** `python demos/run_demos.py w16_paths`

**Expected output (excerpt).**

```text
Key output:
  - total_paths: 1089
  - impossible_by_pairwise_distance_W14: 364
  - impossible_by_exact_quadratic_minimum_W15: 48
  - realizable_with_explicit_witness_W16: 677
  - witnesses_using_a_square_boundary_tie: 160
  - example impossible (pairwise) path #0: (0, 0) -> (-1/2, -1/2) -> (-1, -1)  [samples z(0) and z(1/2) would be at squared distance >= 9/32, but arc length 1/2 allows at most 1/4]
  - example impossible (quadratic) path #49: (0, 0) -> (-1/2, -1/4) -> (-3/4, 1/2)  [minimum over both rounding squares of |z(1/2)|^2/4 + |z(1)-z(1/2)|^2 is 85/256 > 5/16, but real samples give at most 1/16 + 1/4 = 5/16]
  - example realizable path #38: (0, 0) -> (-1/2, -1/4) -> (-1, -1/2)
  - witness samples for #38: z(1/2) = (-61/128, -19/128), z(1) = (-113/128, -49/128), |z(1/2)|^2 = 2041/8192, |z(1)-z(1/2)|^2 = 901/4096 (both <= 1/4)
Checker   : ACCEPTED_W16_EXACT_CLOSED_SAMPLE_FIBERS {"boundary_choosing_witnesses": 160, "closed_liftable": 677, "complete": true, "dual_excluded": 48, "model": "closed_set_valued_nearest_rounding", "pairwise_excluded": 364, "total": 1089, "witnesses_checked": 677}
Negative control: Tampered certificate: witness sample z(1) for path #38 moved to (-111/128, -1/2), 1/128 outside its closed rounding square.
  expected: checker rejects
  observed: REJECTED  [ValueError: rational samples outside their closed quantization squares]
Result    : PASS (2.35 s)
```

---

## fbe_exclusion

**What it shows.** Statement: *this specific unit worm fits in this given polygon under no
rotation, reflection or translation.*

- **The worm** (`CrossAudit4_9_20`) is a 4-segment polyline. Its segment lengths are 9/20, 1/6,
  1/24 and 41/120, which sum to exactly 1. Its exact rational turns are given by the Cayley
  parameters 1, 1/4 and 1/8.
- **The polygon** is a given 9-vertex convex polygon with exact rational vertices. Its vertices
  are the convex hull of the FBE-R01 curve placements.

The certificate splits all of O(2) into 4 charts: reflection or not, times one of the two
half-turns of rotation. It covers each chart's Cayley angle parameter t ∈ [−1, 1] with dyadic
intervals, 23 leaves in total. On each leaf it names three polygon edges and three worm
vertices. Positive Farkas multipliers make the three edge normals sum to zero, which cancels
every translation. What remains is a quadratic in t, and it is strictly positive on the whole
interval. So in every orientation, at least one of the three worm vertices lies outside the
polygon.

The checker function `verify_all_o2_farkas_unsat` from `moser_fbe_r02_checker` recomputes all
of this in exact fractions. It checks:
- the polygon's convexity and outward normals;
- that the chart and interval coverage has no gaps;
- the multipliers;
- the quadratic coefficients and their exact minima.

The worm is rebuilt on the demo side from its lengths and turns, and its unit length is checked
exactly before it is handed to the checker.

**Control.** The same leaves are presented for the polygon enlarged ×2. The enlarged polygon
does hold the worm: the demo checks an explicit translation by (−1/4, −1/8). The checker rejects
the certificate.

**What it does NOT show.**
- It covers one curve and one polygon. Nothing is claimed about universal covers, the Moser
  constant, areas or optimality. The polygon is not presented as an "equilibrium shape".
- It uses only the FBE-R02 exclusion against the FBE-R01 polygon. FBE-R00 is not used: its
  checker failed the audit.
- The run calls the exclusion builder and the exclusion checker directly, so it takes about
  0.15 s. The full FBE-R02 bundle (`scripts/run_agpm_moser_fbe_r02.py`, about 12 s) also
  certifies area, KKT and bridge items. Those are not part of this demo, and the audit rates
  their area wording conditional.

**Command.** `python demos/run_demos.py fbe_exclusion`

**Expected output (excerpt).**

```text
Key output:
  - worm: polyline with segment lengths 9/20, 1/6, 1/24, 41/120 (total exactly 1); turns given by Cayley parameters 1, 1/4, 1/8 (90, ~28.07, ~14.25 degrees)
  - worm_vertices: (0, 0) -> (9/20, 0) -> (9/20, 1/6) -> (439/1020, 83/408) -> (13283/66300, 7559/16575)
  - polygon_vertex_count: 9
  - polygon_vertices: (-1/2, 0), (-233/1000, -141/1000), (809/41780, -299419/2089000), (71/1000, -141/1000), (2669267/10001000, -1310141/10001000), (93/250, -9/125), (1/2, 0), (6434067/599105000, 177936579/599105000), (207538203/25092509000, 7450309831/25092509000)
  - polygon_area_exact: 15878231055723816501/62808072891371210000 (~0.252805)
  - leaves: 23 dyadic angle intervals over 4 charts (rotation half x reflection), max depth 5
  - robustness_margin_eps (FBE-R02 L1 thickness): 0.000428... > 1/3000
  - sample_leaf: angle chart (mirror=1, half=1), t in [-1, -1/2], facets [1, 6, 8], worm vertices [1, 4, 0], min of certificate quadratic = 0.095551... > 0
Checker   : ACCEPTED: FBE_R01_K_fbe_ddc0995: verified 23 leaves (eps > 1/3000)
Negative control: Tampered certificate: the same leaves presented for the polygon enlarged x2 (which does hold the worm: translate it by (-1/4, -1/8)).
  expected: checker rejects; the explicit placement fits the enlarged polygon
  observed: REJECTED; worm fits enlarged polygon: true  [FBE_R01_K_fbe_ddc0995: quadratic coeffs mismatch]
Result    : PASS (0.13 s)
```

---

## Summary line of a full run

```text
SUMMARY: 6/6 demos behaved as expected in 2.7 s
  PASS  m15_sqrt2
  PASS  m13_farkas
  PASS  m0_pi_annulus
  PASS  m8_fourier_motzkin
  PASS  w16_paths
  PASS  fbe_exclusion
```

The timings above come from one Windows run on Python 3.14.5. The demos were also run on
Python 3.13 from a fresh `git clone`.
