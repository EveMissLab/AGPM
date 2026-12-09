-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.
-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.
import AGPMFormalM28.Basic

namespace AGPMFormalM28.Certificates

theorem m28_m26_scoped_m25_quad_conditional
    (Atom : SourceLiteral → Prop)
    (native_SEED : ((Atom (⟨"M15", "156ecc60e1e6c39c822f41b70de0a52988d297197353dd234dfae9bd8cb471f3", "EXISTS", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "63f28bfedad9df3a46e6c8aa898fd41e7175efd3d29427f040c8545b3e900eec", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "156ecc60e1e6c39c822f41b70de0a52988d297197353dd234dfae9bd8cb471f3", "EXISTS", true⟩ : SourceLiteral))))
    : ((Atom (⟨"M15", "156ecc60e1e6c39c822f41b70de0a52988d297197353dd234dfae9bd8cb471f3", "EXISTS", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "63f28bfedad9df3a46e6c8aa898fd41e7175efd3d29427f040c8545b3e900eec", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "156ecc60e1e6c39c822f41b70de0a52988d297197353dd234dfae9bd8cb471f3", "EXISTS", true⟩ : SourceLiteral))) := by
  have n_SEED : ((Atom (⟨"M15", "156ecc60e1e6c39c822f41b70de0a52988d297197353dd234dfae9bd8cb471f3", "EXISTS", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "63f28bfedad9df3a46e6c8aa898fd41e7175efd3d29427f040c8545b3e900eec", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "156ecc60e1e6c39c822f41b70de0a52988d297197353dd234dfae9bd8cb471f3", "EXISTS", true⟩ : SourceLiteral))) := by
    intro h_0
    exact native_SEED h_0
  have n_J : ((Atom (⟨"M15", "156ecc60e1e6c39c822f41b70de0a52988d297197353dd234dfae9bd8cb471f3", "EXISTS", false⟩ : SourceLiteral))) → ((Atom (⟨"M22", "63f28bfedad9df3a46e6c8aa898fd41e7175efd3d29427f040c8545b3e900eec", "EXISTS", false⟩ : SourceLiteral)) ∧ (Atom (⟨"M15", "156ecc60e1e6c39c822f41b70de0a52988d297197353dd234dfae9bd8cb471f3", "EXISTS", true⟩ : SourceLiteral))) := by
    intro h_0
    exact (n_SEED h_0)
  intro hroot_0
  exact (n_J hroot_0)

#print axioms m28_m26_scoped_m25_quad_conditional

end AGPMFormalM28.Certificates
