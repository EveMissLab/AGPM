-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_cross_conj_2
    (Atom : SourceLiteral → Prop)
    (native_A : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)))
    (native_B : (Atom (⟨"M22", "f442ce5fc34dbdbcfc1d825af9a4f755bb77dc15e3c2eb594dd34d99e4f1d06a", "FORALL", true⟩ : SourceLiteral)))
    : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) := by
  have n_A : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) := by
    exact native_A
  have n_B : (Atom (⟨"M22", "f442ce5fc34dbdbcfc1d825af9a4f755bb77dc15e3c2eb594dd34d99e4f1d06a", "FORALL", true⟩ : SourceLiteral)) := by
    exact native_B
  have n_JOINT : ((Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) ∧ (Atom (⟨"M22", "f442ce5fc34dbdbcfc1d825af9a4f755bb77dc15e3c2eb594dd34d99e4f1d06a", "FORALL", true⟩ : SourceLiteral))) := by
    exact And.intro (n_A) (n_B)
  have n_LEFT : (Atom (⟨"M22", "50a95088ec530ac0c48c0a6da427ef2e27a87a8954aab9fbf69219b9c23b2bca", "FORALL", true⟩ : SourceLiteral)) := by
    exact (And.left n_JOINT)
  exact n_LEFT

#print axioms m28_m26_cross_conj_2

end AGPMFormalM28.Certificates
