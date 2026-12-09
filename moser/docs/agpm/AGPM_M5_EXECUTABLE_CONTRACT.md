# AGPM-M5｜高維仿射條件 × π 微環胞：有界自適應證明搜尋與獨立證書檢查

**English title:** AGPM-M5: Bounded Adaptive Proof Search for High-Dimensional Affine Constraints Coupled to Two-Dimensional π Microcells  
**Project:** AGPM / EveMissLab  
**Date:** 2026-11-11  
**Version:** v0.1 / offline reference  
**Research design:** Neo.K  
**Algorithm specification & reference implementation:** GPT-6  
**Source:** AGPM-01–12; AGPM-M0–M4 stable bounded references  
**Scientific status:** `FINITE_REFERENCE_TESTED / NOT_A_GENERAL_THEOREM_PROVER / NOT_LEAN_FORMALIZED`  
**RH/GRH status:** `NOT_IN_SCOPE`; no zero matrices, conjecture deductions or claims of proof  
**Canonical mathematical source:** UTF-8 Markdown; formulas use only `$...$` and `$$...$$`.

## 0. Problem statement and boundary

M4 operates over a fixed two-dimensional real source plane, combining one M1 formula, one or more M3 rational π microcells, and a rational grid cell. M5 adds a **bounded, exact, finite-dimensional source hyperbox** and **conjunctive high-dimensional rational affine constraints**. The π microcells and the original M1 formula still act **only on the first two real axes**. Additional axes remain part of the original source tuple and participate in affine inequalities, witnesses, branching and proof checking. No information is discarded when reporting source witnesses.

It is important not to exaggerate the scope. M5 does not introduce a native multi-dimensional π radius or infer all high-dimensional properties from a two-dimensional projection. It does not implement general nonlinear constraints, quantified formulas, a complete SAT/SMT solver, arbitrary dimensionality, or a formal proof of correctness in Lean/Coq. The present proof certificates are **machine-replayable finite mathematical rule certificates** checked by a separate Python module, not certificates accepted by a foundational proof kernel.

The new scientific/engineering contribution is a **source-synchronous proof-search composition**: one adaptive tree can close different branches using entirely different already-verified rules, including a high-dimensional affine contradiction on one branch and an M4 geometric exclusion on another. Search heuristics may be changed without changing what the checker considers valid.

## 1. Exact source semantics

Select a finite source dimension $2\le d\le6$. The input hyperbox is

$$
B=\prod_{i=0}^{d-1}[l_i,u_i),\qquad l_i<u_i,\quad l_i,u_i\in\mathbb{Q}.
$$

Let $\varphi(x_0,x_1)$ be a formula in the **previously checked M1 two-dimensional language**. Let $P_1,\ldots,P_m$ be M3 π microcells or center-point cells defined on the same first two coordinates; $1\le m\le8$. Let each extra condition $\lambda_j$ have the form

$$
\sum_{i=0}^{d-1}a_{ji}x_i+b_j<0
\qquad\hbox{or}\qquad
\sum_{i=0}^{d-1}a_{ji}x_i+b_j\le0,
$$

where all coefficients are rational and the constraints are interpreted **conjunctively**. The target source set is

$$
S=B\cap\bigl\{x:\varphi(x_0,x_1)\bigr\}\cap
\bigcap_{k=1}^{m}\bigl\{x:(x_0,x_1)\in P_k\bigr\}\cap
\bigcap_{j=1}^{q}\bigl\{x:\lambda_j(x)\bigr\}.
$$

No variable at index $2$ or above is existentially erased. Source witnesses are **entire $d$-tuples**, checked against the exact half-open box, all affine constraints, the M1 formula, and the same M3 microcell predicates. In particular, sharing the same first two coordinates is not evidence that two different high-dimensional assignments agree in truth value.

## 2. Axioms and trusted upstream dependencies

1. `M1`: exact rational predicate syntax, M1 proof checker, logical formula interpretation and positive/negative membership certificates.
2. `M3`: center-versus-microcell distinction; rational L1 projective **non-equal-angle** orientation; certified Machin π intervals; microcell geometry, exclusion and witness certificates.
3. `M4`: independent joint checker over identical two-dimensional source coordinates, with closed-hull conservative radial bounds, split certificates, source witness identity, and symbolic H transport.
4. `AGPM-04/09` paper-level assumption: a radial homeomorphism $H:\mathbb{R}^2\to D_R^\circ$ from the unbounded plane to an open disk. M5 only records **symbolic transport**, not numeric coordinates, native inner-circle micro indices or boundary witnesses.
5. `M5`: one extra layer of exact rational affine arithmetic; every asserted M5 leaf or split is verified by the distinct `m5_checker.py` module. The checker **never imports** the M5 producer or its ranking heuristic. It does depend on the upstream checker stack, so this is **not a separate independently formalized theorem kernel**.

## 3. Reliable linear bound rules

For a linear form $f(x)=\sum_i a_i x_i+b$ over $B$, the closed-hull bounds are

$$
L_B(f)=b+\sum_i a_i\begin{cases}l_i,&a_i\ge0,\\u_i,&a_i<0,\end{cases}
$$

$$
U_B(f)=b+\sum_i a_i\begin{cases}u_i,&a_i\ge0,\\l_i,&a_i<0.\end{cases}
$$

Every source point in $B$ satisfies $L_B(f)\le f(x)\le U_B(f)$. The extrema may be attained only on an excluded upper endpoint; **the bounds remain conservative**.

Certified **exclusion** is permitted when:

- `lt`: $L_B(f)\ge0$;
- `le`: $L_B(f)>0$.

Certified **whole-hyperbox containment** is permitted when:

- `lt`: $U_B(f)<0$;
- `le`: $U_B(f)\le0$.

The strict inequalities deliberately sacrifice some valid endpoint cases to prevent a false proof. Failure to meet any sufficient condition is `UNKNOWN`, not its negation. No theorem is created by rendering a cell or by a heuristic rank.

## 4. Proof-search modes

### 4.1 `EMPTY`

For each active source hyperbox, the producer attempts:

1. `LINEAR_EMPTY`: detect an exact affine condition excluding the entire box.
2. `M4_PROJECTED_EMPTY`: ask M4 for an **independent-source** proof that the two-dimensional formula and all microcells have no common source point in the projected box. This emptiness lifts to the full hyperbox regardless of additional variables.
3. `SPLIT_EMPTY`: choose a rational midpoint of one axis, partition $[l_i,u_i)$ into $[l_i,c)$ and $[c,u_i)$ and recursively prove both children empty. Only **both** child proofs produce a parent proof.

The heuristic gives higher priority to axes that contribute greater uncertainty to high-dimensional affine ranges; the first two axes also have a modest base score because they drive M4 geometry. This ordering is explicitly **untrusted**. The independent checker accepts any legal cut and axis if (and only if) it validates the exact disjoint union and both recursive proofs.

The search has a maximum depth of 3, a 6-axis limit, at most 24 affine constraints, and a finite branch-step budget. The engine is intentionally incomplete and may output `UNKNOWN` even if $S$ is empty.

### 4.2 `FULL`

`FULL_PROVED` requires two independent conditions:

- **Every** high-dimensional affine constraint is certified to hold on the entire source hyperbox.
- The M4 checker certifies that the projected two-dimensional source box is **entirely** inside the M1 formula and all M3 microcells.

This is a universal inclusion certificate, **not** an existence certificate (an empty relevant source set may also be universally included).

### 4.3 `WITNESS`

`WITNESS_PROVED` requires one exact rational tuple $w\in\mathbb{Q}^d$ inside the half-open source box that satisfies all high-dimensional affine constraints. The first two entries must appear as the **same source witness** in a valid M4 certificate, itself checked by M1 and M3. No witness can be recovered solely from an image-space non-empty label.

## 5. Independent checker responsibilities

Every accepted M5 mathematical claim is tied to the serialized source task. The checker reconstructs:

- every source rational from canonical strings, refusing floats, noncanonical encodings and oversized numbers;
- exact open/closed endpoint behavior for all coordinates;
- each high-dimensional affine min/max independently of producer helpers;
- every `SPLIT_EMPTY` child domain and its union/difference-free boundary partition;
- each embedded M4 certificate, including the **exact projection of the current source hyperbox**, its formula, π terms and microcells;
- the whole-dimension witness tuple and the first-two-axis identity with the M4 witness;
- the symbolic-only open-disc transport contract `H × identity`; **no numeric target, native inner-micro label or added boundary witness**.

Any source alteration, split cut/axis alteration, embedded M4 source alteration, false high-dimensional witness, direct assertion of `FULL` or `EMPTY` without correct proof, or attempt to insert target coordinates results in `REJECTED`. `UNKNOWN` is allowed with **no evidence and no witness**, and carries no mathematical consequence.

## 6. Symbolic dual-ring transport (restricted)

The target map in this reference contract is

$$
\widehat H(x_0,\ldots,x_{d-1})
 =\bigl(H(x_0,x_1),x_2,\ldots,x_{d-1}\bigr).
$$

Under the already paper-proved bijectivity of $H$, $\widehat H$ is a bijection between $\mathbb{R}^d$ and $D_R^\circ\times\mathbb{R}^{d-2}$ and preserves **set membership, intersection, emptiness, nonemptiness and exact source witnesses** via symbolic images. This does **not** mean original Euclidean distances, original measures, a newly added circle boundary, nonlinear target inequalities, or native inner microcell addresses are preserved without further proof. No float target coordinates are generated by M5.

## 7. Worked method examples

**Mixed-dimensional source exclusion:** use source $B=[0,4)\times[0,1)\times[0,1)$, one M1 condition $0\le x_0<4$, one M3 first-two-axis microcell with center $(3,0)$ in the first L1 angular quadrant, and high-dimensional affine condition $x_0<2$ (encoded in a length-3 linear predicate). On the parent box, neither individual conservative test is enough. The producer splits at $x_0=2$. M4 certifies the microcell excludes the left half, while the high-dimensional strict affine bound certifies exclusion of the right half. Both child certificates combine to prove the parent intersection empty. Without splitting (`depth=0`), this input returns `UNKNOWN`.

**Projection collision:** two $d=3$ points with identical $(x_0,x_1)$ but distinct $x_2$ can lie in the same M3 microcell but have different truth values for $x_2<1/2$. M5 explicitly checks the full tuple, avoiding an existence certificate derived from the two-dimensional projection alone.

**Finite-dimensional split contradiction:** combine $x_2<1/2$ and $x_2>1/2$. Their conjunction has no source points, but neither affine constraint alone excludes the unsplit interval $[0,1)$. At $x_2=1/2$, the half-open split allows the two branches to be excluded by different strict inequalities. This is a finite **certificate of the exact conjunction**, not evidence that the adaptive heuristic is generally complete.

## 8. Unresolved and negative boundaries

- Up to six dimensions only; extra axes have **affine constraints**, not native multidimensional π microcells.
- M1's original formula remains two-dimensional; M5 does not claim general quantifier elimination or universal theorem completeness.
- No π arclength uniformity: the M3 L1 projective angles are not equal-angle wedges.
- No certified numeric inverse H, no topological extension theorem for the added boundary, and no new actual infinity-point witness.
- No general formalization of the radial homeomorphism or the full checker in Lean.
- No claim that this helps solve RH, GRH, BSD, P vs NP or other open conjectures.
- No measured asymptotic advantage. The search can cost more than simpler methods; the implementation prioritizes correctness and auditability, not benchmark speed.
- `UNKNOWN` means current rules and budget did not produce a certificate. It is **not** formal undecidability.

## 9. Standalone offline replay and evidence

From the zip root, on Windows with local Python 3.10+ (Windows 3.14 remains to be externally tested):

```bat
python scripts\verify_sha256_manifest.py
run_windows_local.bat
```

On POSIX after extracting a zip, invoke `sh run_posix_local.sh` (no executable-bit requirement). All code uses Python standard library. No GitHub Actions, network calls, package installations or login tokens.

Expected outputs: all M0–M5 unit tests, each deterministic M0–M5 replay, independent M1–M5 receipt checking, and the 20 named M5 fixtures. `SHA256_MANIFEST.json` is only a **byte-integrity check against the included manifest**, not a signature of author identity or a proof of mathematical truth. Run the manifest check **before** any replay that regenerates evidence on disk.

## 10. Integration and repository scope

Recommended remote base (already verified by user):

```text
kakon77777-commits/AGPM
feat/agpm-m4-joint-constraint-proofs
```

Suggested offline integration branch (local agent creates and pushes it):

```text
feat/agpm-m5-adaptive-hyperbox-search
```

Only copy **new M5 files** plus updated validation scripts and project README into the existing checkout. Do **not** replace `paper/` or reset `main` or overwrite earlier authenticated local receipts indiscriminately. This zip includes M0–M5 **for reproducible testing**, not as a request to reinitialize the user's repository. A local agent should compare the base commit and new files before staging. No Actions configuration is needed.

## 11. Hand-off verification gates

| Gate | Evidence needed | Status here |
|---|---|---|
| M5 exact finite source schema | Independent checker rejects altered tasks | PASS on test fixtures |
| Adaptive choice versus proof soundness | Checker validates children without importing producer | PASS on finite tests |
| High-dimensional source witnesses | Full tuple checked and M4 projected identity checked | PASS on finite tests |
| π micro / inner-ring contract | Source microcell + symbolic H × identity only | PASS within stated scope |
| Local Linux/POSIX replay | Unit/replay checks from fresh extracted copy | To be recorded after packaging |
| Local Windows Python 3.14 | `run_windows_local.bat` in genuine checkout | NOT_RUN on this system |
| Independent theorem kernel (Lean/Coq) | Entire proofs fully formalized | NOT_RUN |
| RH/GRH claim | Out of scope | NOT_CLAIMED |

**Bottom line:** The M5 checker only accepts a mathematical conclusion if it can independently validate each finite source rule and every embedded M4 proof. The adaptive heuristic can improve a search outcome without becoming a new axiom.
