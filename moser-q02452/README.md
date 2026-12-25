# Q02452: a convex cover of area 0.2452000020 for Moser's worm problem, proved in Lean 4

Let `K` be the convex quadrilateral with vertices

```text
(0, 0)
(8346382/10793159, 0)
(498656083491775/1085646563957501, 1252021835811085/4342586255830004)
(-345524394004/3704085257661, 1724352710615/3292520229032)
```

Every continuous plane curve of length 1 fits in `K` after a plane isometry (rotation, translation, reflection), and

```text
area(K) = 170277969807089389964278243951869835/694445221935278681073460733286937584 = 0.2452000020...
```

Main theorems, in [`MoserWorm/UpperBound/Main.lean`](MoserWorm/UpperBound/Main.lean):

| Theorem | Statement |
|---|---|
| `q02452_isConvexUniversalCover` | `K` is convex and covers every unit arc |
| `q02452_volume` | its Lebesgue measure is exactly the fraction above |
| `optimalArea_le_q02452` | the least area of a convex universal cover is at most that fraction |
| `optimalArea_lt` | the same least area is below 0.24520001 |

The proof covers the whole chain, from continuous curves to the finite certificate. It uses only the axioms `propext`, `Classical.choice` and `Quot.sound`, with no `native_decide` and no `sorry`; `Main.lean` checks this at build time (`audit_axioms`). [`scripts/FlatStatement.lean`](scripts/FlatStatement.lean) restates the result using Mathlib definitions only.

## What this is not

- **Not the lowest bound claimed.** See the table below.
- **Not a bound for covers that allow only rotations and translations** (constant 13a in Tao's list). Reflections are used here, as in Keller's paper and in `moser-record/`.
- **Not independently audited.** The checks listed below were run by the authors. The 2026-12-10 audit covers `moser-record/`, not this folder.

| Source (looked up 2026-12-25; reflections allowed) | Upper bound | Notes |
|---|---|---|
| [Correia, 2026-12-19](https://doi.org/10.5281/zenodo.25421571) | 0.243900 | hexagon; we have not read or checked the files |
| This folder | 0.2452000020 | Lean, including the continuous reduction, no `native_decide` |
| [phainon-commits/moser-worm-02457](https://github.com/phainon-commits/moser-worm-02457) | 0.2454999998 | Lean, uses `native_decide` according to its README; not rerun here |
| [`moser-record/`](../moser-record/) HYB50 | 0.2456899954 | finite certificate; the reduction cites Keller §4 |
| [Keller, arXiv:2609.21968](https://arxiv.org/abs/2609.21968) | 0.2463322372 | Lean, including the continuous reduction |

## How it is built

| Path | Content | Origin |
|---|---|---|
| `MoserWorm/Common/`, `MoserWorm/UpperBound/*.lean` (except `Main.lean`), `MoserWorm/UpperBound/Certificate/` | reduction from curves to a finite contact model | [ethan-keller/moser-worm-improved-bounds](https://github.com/ethan-keller/moser-worm-improved-bounds), commit `9a33941`, Apache-2.0 |
| `MoserWorm/UpperBound/Fast/Checker.lean` | a new kernel checker, definitions only | this project |
| `MoserWorm/UpperBound/Fast/Sound.lean`, `Tree.lean` | its soundness proof | this project |
| `MoserWorm/UpperBound/Fast/Generated/` | the certificate as Lean data: 108,078 leaves in 616 subtree theorems, 561 placements | written by `scripts/generate.py` |
| `cert_Q02452.json.gz` | the source certificate | AGPM prover |

Two upstream files are modified, for the new shape only: `Certificate/Spec.lean` (`tLit`, `hLit`, `rayA`, `rayB`) and `Shape.lean` (`vK`, `areaK`, and the chord bound 51/50). `lakefile.toml` has a new project name and a `globs` line. Upstream's lower bound, certificates and kernel checker are not included.

**Why a new checker.** From its published build time, upstream's rational-arithmetic checker needs about 3.35 s per leaf, or roughly 100 CPU hours for this certificate. The new one takes about 0.02 s per leaf. It writes every force as an integer over the common denominator 2^191. Each row of the certificate already has total force zero, so rounding the multipliers to integers keeps the balance exact and leaves only inequalities to check, which the kernel does with its built-in natural-number arithmetic.

**What is trusted.** `scripts/generate.py` and the prover are not trusted. Lean rechecks the inequalities of every leaf, all 93 contact directions, and the orthogonal matrix and both escape rows of all 561 placements.

## Build

Requires [elan](https://github.com/leanprover/elan); the Lean and Mathlib versions are pinned.

```sh
lake exe cache get
lake build
lake env lean scripts/FlatStatement.lean
```

With Mathlib already built, `lake build` took about 10 minutes on 4 cores with 15 GB of memory.

To regenerate the Lean data from the certificate (byte-identical output):

```sh
python3 scripts/generate.py cert_Q02452.json.gz MoserWorm/UpperBound/Fast/Generated
```

## Checks run on 2026-12-25

- `lake build --no-cache` succeeded for all 2,779 jobs. Mathlib was compiled from source, because the cache host was not reachable; `lake exe cache get` is therefore untested here.
- `leanchecker` replayed each of the 155 project modules separately; all exited 0. Mathlib was not replayed. Allow several GB of memory per process.
- Lean rejected five tampered inputs: one flipped multiplier bit, one deleted leaf, one swapped placement, one changed number in an escape row, and the area numerator reduced by 1. The untouched control passed.
- Two exact-rational Python checkers accepted all 108,078 leaves of `cert_Q02452.json.gz`: the logic of `moser-record/upper_bound_sub0246/verify_ub_certificate.py` and that of the independent checker from the 2026-12-10 audit, each split into four shards. The smallest force bound is 1.0000000233.

SHA-256 of `cert_Q02452.json.gz`: `22cfa90b812f640b7d3b662697c77de0adb08e2c2fc685ad543308d689978f2d`

## License

[Apache License 2.0](LICENSE) for all code in this folder, including the parts from Keller's repository; the two modified upstream files say so at the top. The certificate and this document follow the repository's CC BY 4.0.
