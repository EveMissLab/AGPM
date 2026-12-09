-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_discharge_mp_2
    (Atom : SourceLiteral → Prop)
    (native_FACT : (Atom (⟨"M22", "ff1a33071d8b59660f134a16c62b595280d3ce46b836a4b6dd88ca4c1c0ad4e4", "EXISTS", true⟩ : SourceLiteral)))
    : (Atom (⟨"M22", "ff1a33071d8b59660f134a16c62b595280d3ce46b836a4b6dd88ca4c1c0ad4e4", "EXISTS", true⟩ : SourceLiteral)) := by
  have n_FACT : (Atom (⟨"M22", "ff1a33071d8b59660f134a16c62b595280d3ce46b836a4b6dd88ca4c1c0ad4e4", "EXISTS", true⟩ : SourceLiteral)) := by
    exact native_FACT
  have n_H : ((Atom (⟨"M22", "ff1a33071d8b59660f134a16c62b595280d3ce46b836a4b6dd88ca4c1c0ad4e4", "EXISTS", true⟩ : SourceLiteral))) → (Atom (⟨"M22", "ff1a33071d8b59660f134a16c62b595280d3ce46b836a4b6dd88ca4c1c0ad4e4", "EXISTS", true⟩ : SourceLiteral)) := by
    intro h_0
    exact h_0
  have n_INTRO : ((Atom (⟨"M22", "ff1a33071d8b59660f134a16c62b595280d3ce46b836a4b6dd88ca4c1c0ad4e4", "EXISTS", true⟩ : SourceLiteral)) → (Atom (⟨"M22", "ff1a33071d8b59660f134a16c62b595280d3ce46b836a4b6dd88ca4c1c0ad4e4", "EXISTS", true⟩ : SourceLiteral))) := by
    intro h_discharge
    exact (n_H h_discharge)
  have n_REAPPLY : (Atom (⟨"M22", "ff1a33071d8b59660f134a16c62b595280d3ce46b836a4b6dd88ca4c1c0ad4e4", "EXISTS", true⟩ : SourceLiteral)) := by
    exact (n_INTRO) (n_FACT)
  have n_MATCH : (Atom (⟨"M22", "ff1a33071d8b59660f134a16c62b595280d3ce46b836a4b6dd88ca4c1c0ad4e4", "EXISTS", true⟩ : SourceLiteral)) := by
    exact (And.left (And.intro n_REAPPLY n_FACT))
  exact n_MATCH

#print axioms m28_m26_discharge_mp_2

end AGPMFormalM28.Certificates
