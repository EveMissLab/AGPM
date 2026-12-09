-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_discharge_mp_1
    (Atom : SourceLiteral → Prop)
    (native_FACT : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)))
    : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) := by
  have n_FACT : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) := by
    exact native_FACT
  have n_H : ((Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral))) → (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) := by
    intro h_0
    exact h_0
  have n_INTRO : ((Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) → (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral))) := by
    intro h_discharge
    exact (n_H h_discharge)
  have n_REAPPLY : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) := by
    exact (n_INTRO) (n_FACT)
  exact n_REAPPLY

#print axioms m28_m26_discharge_mp_1

end AGPMFormalM28.Certificates
