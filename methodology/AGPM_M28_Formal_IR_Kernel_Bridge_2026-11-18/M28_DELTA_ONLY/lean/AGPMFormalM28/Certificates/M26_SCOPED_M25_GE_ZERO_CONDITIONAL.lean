-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_scoped_m25_ge_zero_conditional
    (Atom : SourceLiteral → Prop)
    (native_SEED : ((Atom (⟨"M15", "3ca79474b88357994feb6e82d7979552059acd13336be90969b415a7fca6ee71", "FORALL", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "53b184f9a2c3ea83668dd5886c8ad75d35e0e77771ab772bb0b71e3166d9cdf1", "FORALL", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "3ca79474b88357994feb6e82d7979552059acd13336be90969b415a7fca6ee71", "FORALL", true⟩ : SourceLiteral))))
    : ((Atom (⟨"M15", "3ca79474b88357994feb6e82d7979552059acd13336be90969b415a7fca6ee71", "FORALL", false⟩ : SourceLiteral)) → ((Atom (⟨"M22", "53b184f9a2c3ea83668dd5886c8ad75d35e0e77771ab772bb0b71e3166d9cdf1", "FORALL", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "3ca79474b88357994feb6e82d7979552059acd13336be90969b415a7fca6ee71", "FORALL", true⟩ : SourceLiteral)))) := by
  have n_SEED : ((Atom (⟨"M15", "3ca79474b88357994feb6e82d7979552059acd13336be90969b415a7fca6ee71", "FORALL", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "53b184f9a2c3ea83668dd5886c8ad75d35e0e77771ab772bb0b71e3166d9cdf1", "FORALL", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "3ca79474b88357994feb6e82d7979552059acd13336be90969b415a7fca6ee71", "FORALL", true⟩ : SourceLiteral))) := by
    intro h_0
    exact native_SEED h_0
  have n_J : ((Atom (⟨"M15", "3ca79474b88357994feb6e82d7979552059acd13336be90969b415a7fca6ee71", "FORALL", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "53b184f9a2c3ea83668dd5886c8ad75d35e0e77771ab772bb0b71e3166d9cdf1", "FORALL", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "3ca79474b88357994feb6e82d7979552059acd13336be90969b415a7fca6ee71", "FORALL", true⟩ : SourceLiteral))) := by
    intro h_0
    exact (n_SEED h_0)
  have n_DISCHARGED : ((Atom (⟨"M15", "3ca79474b88357994feb6e82d7979552059acd13336be90969b415a7fca6ee71", "FORALL", false⟩ : SourceLiteral)) → ((Atom (⟨"M22", "53b184f9a2c3ea83668dd5886c8ad75d35e0e77771ab772bb0b71e3166d9cdf1", "FORALL", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "3ca79474b88357994feb6e82d7979552059acd13336be90969b415a7fca6ee71", "FORALL", true⟩ : SourceLiteral)))) := by
    intro h_discharge
    exact (n_J h_discharge)
  exact n_DISCHARGED

#print axioms m28_m26_scoped_m25_ge_zero_conditional

end AGPMFormalM28.Certificates
