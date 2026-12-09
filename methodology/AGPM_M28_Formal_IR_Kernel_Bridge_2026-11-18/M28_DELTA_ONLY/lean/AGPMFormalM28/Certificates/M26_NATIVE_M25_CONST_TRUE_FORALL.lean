-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_native_m25_const_true_forall
    (Atom : SourceLiteral → Prop)
    (native_BASE : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)))
    : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) := by
  have n_BASE : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) := by
    exact native_BASE
  have n_A : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) := by
    exact n_BASE
  exact n_A

#print axioms m28_m26_native_m25_const_true_forall

end AGPMFormalM28.Certificates
