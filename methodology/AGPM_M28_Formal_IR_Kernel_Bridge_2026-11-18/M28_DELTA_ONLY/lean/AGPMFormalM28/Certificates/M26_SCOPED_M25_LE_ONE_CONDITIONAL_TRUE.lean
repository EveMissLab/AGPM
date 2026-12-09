-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_scoped_m25_le_one_conditional_true
    (Atom : SourceLiteral → Prop)
    (native_SEED : ((Atom (⟨"M15", "aef415590accee3003eccaa1df43d10c18791d8fca228b1a72815f273512cfe8", "EXISTS", true⟩ : SourceLiteral))) → ((Atom (⟨"M22", "1d33fdc2766d57bf06f17828a918f1b39483a787be55b81521d9931cca3950f3", "EXISTS", true⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "aef415590accee3003eccaa1df43d10c18791d8fca228b1a72815f273512cfe8", "EXISTS", true⟩ : SourceLiteral))))
    : ((Atom (⟨"M15", "aef415590accee3003eccaa1df43d10c18791d8fca228b1a72815f273512cfe8", "EXISTS", true⟩ : SourceLiteral)) → ((Atom (⟨"M22", "1d33fdc2766d57bf06f17828a918f1b39483a787be55b81521d9931cca3950f3", "EXISTS", true⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "aef415590accee3003eccaa1df43d10c18791d8fca228b1a72815f273512cfe8", "EXISTS", true⟩ : SourceLiteral)))) := by
  have n_SEED : ((Atom (⟨"M15", "aef415590accee3003eccaa1df43d10c18791d8fca228b1a72815f273512cfe8", "EXISTS", true⟩ : SourceLiteral))) → ((Atom (⟨"M22", "1d33fdc2766d57bf06f17828a918f1b39483a787be55b81521d9931cca3950f3", "EXISTS", true⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "aef415590accee3003eccaa1df43d10c18791d8fca228b1a72815f273512cfe8", "EXISTS", true⟩ : SourceLiteral))) := by
    intro h_0
    exact native_SEED h_0
  have n_J : ((Atom (⟨"M15", "aef415590accee3003eccaa1df43d10c18791d8fca228b1a72815f273512cfe8", "EXISTS", true⟩ : SourceLiteral))) → ((Atom (⟨"M22", "1d33fdc2766d57bf06f17828a918f1b39483a787be55b81521d9931cca3950f3", "EXISTS", true⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "aef415590accee3003eccaa1df43d10c18791d8fca228b1a72815f273512cfe8", "EXISTS", true⟩ : SourceLiteral))) := by
    intro h_0
    exact (n_SEED h_0)
  have n_DISCHARGED : ((Atom (⟨"M15", "aef415590accee3003eccaa1df43d10c18791d8fca228b1a72815f273512cfe8", "EXISTS", true⟩ : SourceLiteral)) → ((Atom (⟨"M22", "1d33fdc2766d57bf06f17828a918f1b39483a787be55b81521d9931cca3950f3", "EXISTS", true⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "aef415590accee3003eccaa1df43d10c18791d8fca228b1a72815f273512cfe8", "EXISTS", true⟩ : SourceLiteral)))) := by
    intro h_discharge
    exact (n_J h_discharge)
  exact n_DISCHARGED

#print axioms m28_m26_scoped_m25_le_one_conditional_true

end AGPMFormalM28.Certificates
