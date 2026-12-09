(* AGPM-M28 Rocq secondary-backend PROPOSAL; NOT COMPILED IN MODEL ENVIRONMENT. *)
Section AGPMProofRules.
Variables P Q : Prop.
Theorem agpm_native_requires_evidence : P -> P.
Proof. intros h; exact h. Qed.
Theorem agpm_and_intro : P -> Q -> P /\ Q.
Proof. intros hp hq; split; assumption. Qed.
Theorem agpm_and_elim_left : P /\ Q -> P.
Proof. intros h; exact (proj1 h). Qed.
Theorem agpm_imp_intro : (P -> Q) -> (P -> Q).
Proof. intros h; exact h. Qed.
Theorem agpm_modus_ponens : (P -> Q) -> P -> Q.
Proof. intros h hp; apply h; exact hp. Qed.
End AGPMProofRules.
