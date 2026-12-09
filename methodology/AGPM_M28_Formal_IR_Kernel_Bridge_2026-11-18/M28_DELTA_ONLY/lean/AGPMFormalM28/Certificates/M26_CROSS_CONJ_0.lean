-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_cross_conj_0
    (Atom : SourceLiteral → Prop)
    (native_A : ((Atom (⟨"M22", "14315d4a84c4c5084dee442d88d459c07f033d7d5d38221233cb2922217f3c10", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "e0d353e82b9b32dab5bf6cfa736da9155c025aaaa3374a89258597b458aaef85", "EXISTS", false⟩ : SourceLiteral))))
    (native_B : ((Atom (⟨"M22", "48c4aaa29010426bb4a7a1baf7c1f69042e38426244f2f9ef12bddbd50618320", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "8fe6396b8fb1bfacca089c3b534f432a51d4c5ed9d88efa7a2a896a096b9145d", "EXISTS", false⟩ : SourceLiteral))))
    : ((Atom (⟨"M22", "14315d4a84c4c5084dee442d88d459c07f033d7d5d38221233cb2922217f3c10", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "e0d353e82b9b32dab5bf6cfa736da9155c025aaaa3374a89258597b458aaef85", "EXISTS", false⟩ : SourceLiteral))) := by
  have n_A : ((Atom (⟨"M22", "14315d4a84c4c5084dee442d88d459c07f033d7d5d38221233cb2922217f3c10", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "e0d353e82b9b32dab5bf6cfa736da9155c025aaaa3374a89258597b458aaef85", "EXISTS", false⟩ : SourceLiteral))) := by
    exact native_A
  have n_B : ((Atom (⟨"M22", "48c4aaa29010426bb4a7a1baf7c1f69042e38426244f2f9ef12bddbd50618320", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "8fe6396b8fb1bfacca089c3b534f432a51d4c5ed9d88efa7a2a896a096b9145d", "EXISTS", false⟩ : SourceLiteral))) := by
    exact native_B
  have n_JOINT : (((Atom (⟨"M22", "14315d4a84c4c5084dee442d88d459c07f033d7d5d38221233cb2922217f3c10", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "e0d353e82b9b32dab5bf6cfa736da9155c025aaaa3374a89258597b458aaef85", "EXISTS", false⟩ : SourceLiteral))) ∧ ((Atom (⟨"M22", "48c4aaa29010426bb4a7a1baf7c1f69042e38426244f2f9ef12bddbd50618320", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "8fe6396b8fb1bfacca089c3b534f432a51d4c5ed9d88efa7a2a896a096b9145d", "EXISTS", false⟩ : SourceLiteral)))) := by
    exact And.intro (n_A) (n_B)
  have n_LEFT : ((Atom (⟨"M22", "14315d4a84c4c5084dee442d88d459c07f033d7d5d38221233cb2922217f3c10", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "e0d353e82b9b32dab5bf6cfa736da9155c025aaaa3374a89258597b458aaef85", "EXISTS", false⟩ : SourceLiteral))) := by
    exact (And.left n_JOINT)
  exact n_LEFT

#print axioms m28_m26_cross_conj_0

end AGPMFormalM28.Certificates
