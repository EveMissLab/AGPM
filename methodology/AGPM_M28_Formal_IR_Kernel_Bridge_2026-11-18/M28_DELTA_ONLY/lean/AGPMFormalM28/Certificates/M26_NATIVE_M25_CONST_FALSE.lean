-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_native_m25_const_false
    (Atom : SourceLiteral → Prop)
    (native_BASE : ((Atom (⟨"M22", "14315d4a84c4c5084dee442d88d459c07f033d7d5d38221233cb2922217f3c10", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "e0d353e82b9b32dab5bf6cfa736da9155c025aaaa3374a89258597b458aaef85", "EXISTS", false⟩ : SourceLiteral))))
    : ((Atom (⟨"M22", "14315d4a84c4c5084dee442d88d459c07f033d7d5d38221233cb2922217f3c10", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "e0d353e82b9b32dab5bf6cfa736da9155c025aaaa3374a89258597b458aaef85", "EXISTS", false⟩ : SourceLiteral))) := by
  have n_BASE : ((Atom (⟨"M22", "14315d4a84c4c5084dee442d88d459c07f033d7d5d38221233cb2922217f3c10", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "e0d353e82b9b32dab5bf6cfa736da9155c025aaaa3374a89258597b458aaef85", "EXISTS", false⟩ : SourceLiteral))) := by
    exact native_BASE
  have n_A : ((Atom (⟨"M22", "14315d4a84c4c5084dee442d88d459c07f033d7d5d38221233cb2922217f3c10", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "e0d353e82b9b32dab5bf6cfa736da9155c025aaaa3374a89258597b458aaef85", "EXISTS", false⟩ : SourceLiteral))) := by
    exact n_BASE
  have n_B : ((Atom (⟨"M22", "14315d4a84c4c5084dee442d88d459c07f033d7d5d38221233cb2922217f3c10", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "e0d353e82b9b32dab5bf6cfa736da9155c025aaaa3374a89258597b458aaef85", "EXISTS", false⟩ : SourceLiteral))) := by
    exact n_A
  exact n_B

#print axioms m28_m26_native_m25_const_false

end AGPMFormalM28.Certificates
