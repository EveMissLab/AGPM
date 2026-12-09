import Init

/-!
AGPM–M28 trusted *propositional lifting* library (Lean 4, standard Init only).
No proof of M25's numeric or geometric leaf semantics is claimed here.
Importing this library does not grant any assertion about an AGPM source.
-/

namespace AGPMFormalM28

structure SourceLiteral where
  system : String
  sourceSHA : String
  quantifier : String
  polarity : Bool
  deriving Repr, DecidableEq

inductive Formula where
  | literal : SourceLiteral → Formula
  | conj : Formula → Formula → Formula
  | implies : Formula → Formula → Formula
  deriving Repr, DecidableEq

-- The interpretation of a source literal is an explicit semantic parameter.
-- A string/fingerprint is NOT by itself a proof of source mathematics.
def denote (Atom : SourceLiteral → Prop) : Formula → Prop
  | .literal s => Atom s
  | .conj a b => denote Atom a ∧ denote Atom b
  | .implies a b => denote Atom a → denote Atom b

-- These eight rules are *logical implications*. M25_NATIVE is a parameter,
-- not an axiom identifying a hash with a mathematical proposition.
theorem native_requires_evidence {P : Prop} (nativeProof : P) : P := nativeProof
theorem assume_literal {P : Prop} (h : P) : P := h
theorem alias {P : Prop} (h : P) : P := h
theorem and_intro {P Q : Prop} (hp : P) (hq : Q) : P ∧ Q := ⟨hp,hq⟩
theorem and_elim_left {P Q : Prop} (h : P ∧ Q) : P := h.1
theorem and_elim_right {P Q : Prop} (h : P ∧ Q) : Q := h.2
theorem implies_intro {P Q : Prop} (h : P → Q) : P → Q := h
theorem modus_ponens {P Q : Prop} (hpq : P → Q) (hp : P) : Q := hpq hp
theorem concordance {P : Prop} (h1 : P) (_h2 : P) : P := h1

-- Semantic reading of the constructors: no native leaf theorem is assumed.
theorem denote_conj {I : SourceLiteral → Prop} {a b : Formula}
    (ha : denote I a) (hb : denote I b) : denote I (.conj a b) := ⟨ha, hb⟩

theorem denote_imp {I : SourceLiteral → Prop} {a b : Formula}
    (h : denote I a → denote I b) : denote I (.implies a b) := h

#print axioms native_requires_evidence
#print axioms denote_conj
#print axioms denote_imp

end AGPMFormalM28
