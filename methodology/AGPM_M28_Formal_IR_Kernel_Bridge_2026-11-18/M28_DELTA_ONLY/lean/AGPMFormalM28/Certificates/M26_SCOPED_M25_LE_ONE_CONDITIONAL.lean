-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_scoped_m25_le_one_conditional
    (Atom : SourceLiteral → Prop)
    (native_SEED : ((Atom (⟨"M15", "21bb6bd73d6904dc82ccec0968f16c2689bc9976d86ed5d61c0fc304e0b63d20", "EXISTS", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "f7d94ed298d97c18ca95473cc18c67ddc40ccd59bc30738659ff2b97d8a2d67a", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "21bb6bd73d6904dc82ccec0968f16c2689bc9976d86ed5d61c0fc304e0b63d20", "EXISTS", true⟩ : SourceLiteral))))
    : ((Atom (⟨"M15", "21bb6bd73d6904dc82ccec0968f16c2689bc9976d86ed5d61c0fc304e0b63d20", "EXISTS", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "f7d94ed298d97c18ca95473cc18c67ddc40ccd59bc30738659ff2b97d8a2d67a", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "21bb6bd73d6904dc82ccec0968f16c2689bc9976d86ed5d61c0fc304e0b63d20", "EXISTS", true⟩ : SourceLiteral))) := by
  have n_SEED : ((Atom (⟨"M15", "21bb6bd73d6904dc82ccec0968f16c2689bc9976d86ed5d61c0fc304e0b63d20", "EXISTS", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "f7d94ed298d97c18ca95473cc18c67ddc40ccd59bc30738659ff2b97d8a2d67a", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "21bb6bd73d6904dc82ccec0968f16c2689bc9976d86ed5d61c0fc304e0b63d20", "EXISTS", true⟩ : SourceLiteral))) := by
    intro h_0
    exact native_SEED h_0
  have n_J : ((Atom (⟨"M15", "21bb6bd73d6904dc82ccec0968f16c2689bc9976d86ed5d61c0fc304e0b63d20", "EXISTS", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "f7d94ed298d97c18ca95473cc18c67ddc40ccd59bc30738659ff2b97d8a2d67a", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "21bb6bd73d6904dc82ccec0968f16c2689bc9976d86ed5d61c0fc304e0b63d20", "EXISTS", true⟩ : SourceLiteral))) := by
    intro h_0
    exact (n_SEED h_0)
  intro hroot_0
  exact (n_J hroot_0)

#print axioms m28_m26_scoped_m25_le_one_conditional

end AGPMFormalM28.Certificates
