-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_cross_conj_1
    (Atom : SourceLiteral → Prop)
    (native_A : (Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)))
    (native_B : ((Atom (⟨"M22", "cb8a0273fcd8ae864b225cd5269401a57f89480850bd5b534f7e0b367c3a64e4", "EXISTS", true⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "3a2d69c097250efe8472c2dcc28fc50fac8f1a97378406091ef50ad1a17a2074", "EXISTS", true⟩ : SourceLiteral))))
    : ((Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)) ∧ ((Atom (⟨"M22", "cb8a0273fcd8ae864b225cd5269401a57f89480850bd5b534f7e0b367c3a64e4", "EXISTS", true⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "3a2d69c097250efe8472c2dcc28fc50fac8f1a97378406091ef50ad1a17a2074", "EXISTS", true⟩ : SourceLiteral)))) := by
  have n_A : (Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)) := by
    exact native_A
  have n_B : ((Atom (⟨"M22", "cb8a0273fcd8ae864b225cd5269401a57f89480850bd5b534f7e0b367c3a64e4", "EXISTS", true⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "3a2d69c097250efe8472c2dcc28fc50fac8f1a97378406091ef50ad1a17a2074", "EXISTS", true⟩ : SourceLiteral))) := by
    exact native_B
  have n_JOINT : ((Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)) ∧ ((Atom (⟨"M22", "cb8a0273fcd8ae864b225cd5269401a57f89480850bd5b534f7e0b367c3a64e4", "EXISTS", true⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "3a2d69c097250efe8472c2dcc28fc50fac8f1a97378406091ef50ad1a17a2074", "EXISTS", true⟩ : SourceLiteral)))) := by
    exact And.intro (n_A) (n_B)
  exact n_JOINT

#print axioms m28_m26_cross_conj_1

end AGPMFormalM28.Certificates
