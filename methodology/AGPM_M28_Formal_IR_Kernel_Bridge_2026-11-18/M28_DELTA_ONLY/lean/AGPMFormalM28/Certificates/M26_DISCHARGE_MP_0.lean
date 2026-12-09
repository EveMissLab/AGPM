-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_discharge_mp_0
    (Atom : SourceLiteral → Prop)
    (native_FACT : (Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)))
    : (Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)) := by
  have n_FACT : (Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)) := by
    exact native_FACT
  have n_H : ((Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral))) → (Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)) := by
    intro h_0
    exact h_0
  have n_INTRO : ((Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)) → (Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral))) := by
    intro h_discharge
    exact (n_H h_discharge)
  have n_REAPPLY : (Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)) := by
    exact (n_INTRO) (n_FACT)
  have n_MATCH : (Atom (⟨"M22", "febcfd7d9af0c1ce35afa9864cf089636a868c31d24aebd57129685178fb74c7", "FORALL", false⟩ : SourceLiteral)) := by
    exact (And.left (And.intro n_REAPPLY n_FACT))
  exact n_MATCH

#print axioms m28_m26_discharge_mp_0

end AGPMFormalM28.Certificates
