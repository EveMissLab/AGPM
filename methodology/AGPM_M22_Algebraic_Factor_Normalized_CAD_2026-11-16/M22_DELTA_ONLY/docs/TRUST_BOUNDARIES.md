# M22 Trust Boundaries and Mathematical Proof Obligations

1. A factor list is a *witness*, not a theorem about factorability. Exact coefficient multiplication verifies each original source identity, including powers and rational units.
2. The M20 producer computes Sylvester subresultants using row-based determinants; its separate M20 independent checker uses column recursion. M22 reuses the pinned M20 independent checker rather than trusting M22 producer's subresultant list.
3. Irreducible mod-prime certificates provide a sufficient condition for irreducibility over rational numbers. For degrees two through four, the verifier exhaustively tries every monic modular factor up to half the degree. Missing a suitable small prime is UNKNOWN, not a reducibility assertion.
4. Root brackets are open rational intervals containing exactly one real root. `Sturm` counts all distinct roots in each allowed interval and globally; a root-index label or sample point is never a proof of root existence.
5. The algebraic-field kernel performs exact Euclidean division and sign decisions. These algorithms rely on classical field/Sturm theorems and are not themselves a formally verified proof kernel.
6. The independent checker never imports M22 producer, but does share the M22 low-level exact field and factor identity validators. Mathematical implementation errors in these shared kernels could affect both generator and checker. Optional SymPy audits are independent falsification tests only.
7. `M21_NATIVE` rechecks the entire original parent receipt with the pinned M21 checker. In the `NORMALIZED_LIFT` route, the original source atoms, not their reduced factor substitutes, determine final formula truth.
8. The categorical proof is restricted to the given source schema and finite resource cap. It does not imply arbitrary CAD, full quantifier elimination, RH, GRH, BSD, or Lean/Coq formalization.
9. An SHA-256 digest establishes byte integrity relative to the pinned manifest. It is not a signature of independent mathematical truth.
