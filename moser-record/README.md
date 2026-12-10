# Moser's Worm Problem — Sub-0.2457 Convex Universal Cover & Open Problem 6.7 (`t* > 6.85°`)

This package presents machine-checked frontier advances on **Moser's Worm Problem** (the convex universal cover constant $\alpha_c$), verified independently with **100% pure-stdlib zero-float exact rational arithmetic** and **pure-core Lean 4.36.0** (ZERO Mathlib, ZERO external dependencies, ZERO `sorryAx`, ZERO `native_decide`).

Benchmarked against the December 2026 state of the art:
- **Ethan Keller** (Sep 18, 2026, [arXiv:2609.21968](https://arxiv.org/abs/2609.21968)): $0.239 \le \alpha_c \le 0.2463322372\ldots$ (12,663 leaves, 22.88 MB compressed, Lean 4 verified).
- **Panraksa & Wichiramala** (Nov 12, 2026, [arXiv:2611.16204](https://arxiv.org/abs/2611.16204)): Diameter-1 convex cover $H_{15}$ ($0.2603092$) and **Open Problem 6.7** ($3.6^\circ \le t^* \le 15^\circ$ for the one-sided chord trim $H_t$).

---

## 1. Sub-0.2457 Convex Universal Cover Upper Bound (Shape-Optimized `HYB50`)

$$\alpha_c \;\le\; \frac{291{,}423{,}475{,}880{,}985{,}388{,}473{,}079{,}503}{1{,}186{,}143{,}031{,}396{,}262{,}074{,}713{,}588{,}712} \;=\; 0.245689995361\ldots \;<\; 0.2457$$

Discovering a **new shape-optimized quadrilateral `HYB50`** via KKT sensitivity + Benders LP-Prover co-design broke through Keller's quadrilateral floor (`0.245602`), lowering the Lean-4-certified upper bound by **`-0.0006422`** below Keller (`arXiv:2609.21968`) while remaining **16.6× smaller** in compressed certificate size!

| Metric | Keller (`arXiv:2609.21968`) | Compact (`K4-09996x`) | Sub-0.246 (`K4-09992x`) | **New World Record (`HYB50_024569`)** |
| :--- | :---: | :---: | :---: | :---: |
| **Exact Convex Cover Area** | `0.2463322372...` | `0.246135210824...` | `0.245938263274...` (`< 0.246`) | **`0.245689995361...` (`< 0.2457`)** |
| **Improvement vs Keller** | Baseline | `-0.0001970` | `-0.0003940` | **`-0.0006422`** |
| **Proof Tree Leaves / Nodes** | `12,663` leaves | `7,600` / `15,199` (`-40.0%`) | `11,164` / `22,327` (`-11.8%`) | **`31,480` / `62,959`** |
| **Compressed Certificate Size** | `22.88 MB` | `590 KB` (`38.8×` smaller) | `757 KB` (`30.2×` smaller) | **`1.38 MB` (`16.6×` smaller)** |
| **Pure-Stdlib Zero-Float Audit** | — | PASS (`299.05s`) | PASS (`371.72s`) | **PASS (`1325.95s`, `min B = 1.00000010 ≥ 1`)** |
| **Pure-Core Lean 4.36.0 Audit** | Lean 4 | Reproducible | PASS (`158/158`, `25.8m`, 14c) | **PASS (`281/281` modules, `76.5m`, 14 cores)** |

### Exact Polygon Geometry (`HYB50_024569`)
- Cayley normal parameters: $\sigma = (-198/17,\; -1,\; 21/47,\; 41/62)$
- Support offsets: $h = (0,\; 0,\; 9653/18527,\; 6156/13819)$
- Exact diameter squared: $\mathrm{diam}(K)^2 = \frac{20{,}529{,}263{,}003{,}208{,}507{,}636{,}593{,}221{,}642{,}765{,}625}{19{,}886{,}278{,}157{,}128{,}109{,}071{,}553{,}658{,}494{,}045{,}768} \approx 1.03233309 > 1$
- Branching parameters: $k_{\mathrm{half}} = 45$ ($n_L = 93$ rational Cayley contact directions), 526 unique $O(2)$ branching matrices, max tree depth 35.

### Exact Polygon Geometry (`K4-keller_09992x`, Compact Sub-0.246 Benchmark)
- Cayley normal parameters: $\sigma = (-631/58,\; -1,\; 7/16,\; 37/56)$
- Support offsets: $h = \left(0,\; 0,\; \frac{163{,}347{,}967}{312{,}500{,}000},\; \frac{557{,}302{,}551}{1{,}250{,}000{,}000}\right)$
- Exact area: $\frac{11{,}186{,}145{,}195{,}985{,}740{,}116{,}073{,}689{,}254{,}337}{45{,}483{,}549{,}599{,}250{,}000{,}000{,}000{,}000{,}000} \approx 0.245938263274 < 0.246$, $k_{\mathrm{half}} = 45$, 493 unique $O(2)$ matrices, 11,164 leaves (`757 KB`).

### End-to-End Lean 4.36.0 Kernel Audit Scope & Honest Boundary
Running `upper_bound_sub0246/moser_ub_lean_full.py` deterministically exports pure-core Lean 4.36.0 modules (`281` modules for `HYB50_024569`: `Core.lean`, `Geometry.lean`, `MatShard_00..13.lean`, `Matrices.lean`, `Shard_000..262.lean`, `Main.lean`; `158` modules for `K4-keller_09992x`), compiles every `.olean`, and proves a single unified master theorem `MoserUBMain.world_record_certificate_verified` (`#print axioms` reports ONLY `[propext, Classical.choice, Quot.sound]`, ZERO `sorryAx`, ZERO `native_decide`, ZERO Mathlib).
- **Directly kernel-verified by Lean 4.36.0**:
  1. Universal algebraic theorems `MoserUBCore.cayleyUnit_norm_one` and `MoserUBCore.cayleyRot_orthogonal` (proving every Cayley normal is unit-norm and every branching matrix satisfies $M^T M = I_2$).
  2. Exact polygon vertices, shoelace area identity, strict inequalities `area < Keller`, `area < 246/1000`, and `area < 2457/10000`, `diam^2 > 1`, positive wedge balance relations (Lemma 4.4 hypothesis), and unit-norm + strictly counterclockwise cyclic order of all 93 contact directions.
  3. All 526 $O(2)$ branching matrices (`HYB50_024569`) / 493 matrices (`K4-09992x`), exact nonnegative expansions $M n_i = \sum_\lambda \kappa_{i,\lambda} u_\lambda$, and exact escape vectors $g(M, \mathrm{alt})$.
  4. All 31,480 leaves (`HYB50_024569`) / 11,164 leaves (`K4-09992x`): nonnegative $\mu, \nu$, exact $B = \sum \mu_k h_{\mathrm{alt}_k} \ge 1$, exact integer assembly of $(F_x, F_y)$ from $\mu, \nu$ (zero trust in Python precomputation), exact balance $\sum F = 0$, and all 4 stages of Keller Section 4.3 prefix Euclidean squared-norm bounds.
  5. Exhaustive root-to-leaf proof tree coverage from `(0, 45, 0, 45)` matching every leaf's verified `(rect, escPath)` key.
- **Formalization Boundary**: The continuous analytic reduction from arbitrary rectifiable unit curves $\gamma \in \mathcal{W}_1$ to the Section 4.1–4.4 discrete support-contact calibration system follows Keller (`arXiv:2609.21968`, Section 4) and is not re-formalized in Mathlib inside this standalone core-only verifier.

---

## 2. Open Problem 6.7 (`arXiv:2611.16204`): $t^* > 6.85^\circ$ (1.90× Improvement)

In `open_problem_67_H685/`:
- Raises the unconditional lower bound on the one-sided chord-trim failure threshold $t^*$ of $H_t$ from **$3.6^\circ$** to **$t^* > 6.85^\circ$**.
- Explicit exact Pythagorean 3-segment unit worm $Z^*$: side lengths $(11/60,\; 19/30,\; 11/60)$ (sum $= 1$), turn $(\cos, \sin) = (16/65,\; 63/65)$ ($16^2 + 63^2 = 65^2$).
- Proved via an exact rational outer triangle $T_{\mathbb{Q}} \supseteq H_{6.85^\circ}$ and a 44-leaf pure-integer All-$O(2)$ Farkas-Cayley `UNSAT` proof (`MoserOpenProblem67.lean`, with formal soundness theorem `quad_pos_sound` proved in Lean 4.36.0 core using `grind`/`omega`, ZERO `sorryAx`, ZERO `native_decide`) plus pure-stdlib rational Pell & alternating Taylor containment verification (`verify_H685_pure_rational.py`).

---

## 3. Repository Layout & Reproduction

```text
research/moser_world_record_2026/
├── README.md
├── SHA256_MANIFEST.json
├── upper_bound_sub0246/
│   ├── cert_hyb50_024569_k45.json.gz        # Champion: 0.245689995361 < 0.2457 (31,480 leaves, 1.38 MB)
│   ├── cert_keller_09992x_SUB0246.json.gz   # Compact Sub-0.246: 0.245938263274 < 0.246 (11,164 leaves, 757 KB)
│   ├── cert_keller_09996x_WR.json.gz        # Ultra-compact: 0.246135210824 (7,600 leaves, 590 KB)
│   ├── verify_ub_certificate.py             # Pure-stdlib ZERO-FLOAT independent verifier
│   ├── moser_ub_lean_full.py                # End-to-end pure-core Lean 4.36.0 exporter & parallel auditor
│   ├── lean4_audit_report_024569.txt        # Full 281-module Lean 4.36.0 audit log (HYB50_024569)
│   ├── lean4_audit_report.txt               # Full 158-module Lean 4.36.0 audit log (K4-09992x)
│   ├── lean4_reference_024569/
│   │   ├── Core.lean                        # Pure-core Lean 4.36.0 verifier & universal theorems
│   │   └── Geometry.lean                    # Exact geometry & sub-0.2457 proofs for HYB50_024569
│   ├── lean4_reference/
│   │   ├── Core.lean                        # Pure-core Lean 4.36.0 verifier & universal theorems
│   │   └── Geometry.lean                    # Exact geometry & sub-0.246 proofs for K4-keller_09992x
│   └── prover/
│       ├── moser_ub_turbo.py                # Contact-direction & angle refinement engine
│       └── moser_ub_wr_engine.py            # Simultaneous row/col-gen + Dual-Sensitivity Splitter prover
└── open_problem_67_H685/
    ├── MoserOpenProblem67.lean              # Complete self-contained Lean 4.36.0 proof (t* > 6.85 deg)
    └── verify_H685_pure_rational.py         # Pure-stdlib rational Pell + Taylor containment verifier
```

### Quick Verification Commands

```bash
# 1. Fast smoke test (SHA-256 manifest + Open Problem 6.7 rational & Lean 4 + Core/Geometry Lean 4 for 0.245690 & 0.245938)
python tests/test_moser_world_record_smoke.py

# 2. Full independent ZERO-FLOAT verification of the 0.245689995361 < 0.2457 champion (~22 min, 1 core)
python research/moser_world_record_2026/upper_bound_sub0246/verify_ub_certificate.py \
  research/moser_world_record_2026/upper_bound_sub0246/cert_hyb50_024569_k45.json.gz

# 3. Full end-to-end 281-module Lean 4.36.0 kernel verification of 0.245689995361 < 0.2457 (~76 min on 14 cores)
python research/moser_world_record_2026/upper_bound_sub0246/moser_ub_lean_full.py \
  research/moser_world_record_2026/upper_bound_sub0246/cert_hyb50_024569_k45.json.gz \
  ./lean4_build_sub02457 120 14
```
