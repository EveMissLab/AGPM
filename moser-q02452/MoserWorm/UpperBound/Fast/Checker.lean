/-!
# Fast kernel checker for escape-tree certificates

Definitions only. Signed numbers are differences `p - q` of naturals, all data
are integers over one common denominator `Tab.D`, and every recursion is a bare
recursor, so that the Lean kernel evaluates the checker with accelerated
natural-number arithmetic. Soundness is proved in `Fast.Sound`.
-/
namespace MoserWorm.UpperBound.Fast

/-- Evaluate a numeral before passing it on (kernel strictness). -/
@[inline] noncomputable def force {α : Type} (n : Nat) (f : Nat → α) : α :=
  Nat.rec (motive := fun _ => α) (f 0) (fun k _ => f (Nat.succ k)) n

/-- Force entries at labels: `(xp - xn, yp - yn)`. -/
inductive EL where
  | nil : EL
  | cons (l xp xn yp yn : Nat) (t : EL) : EL

/-- Escape row. -/
structure IRow where
  g : EL
  h : Nat

inductive Trie (α : Type) where
  | nil : Trie α
  | node (v : α) (o e : Trie α) : Trie α

noncomputable def Trie.get {α : Type} (d : α) (t : Trie α) : Nat → α :=
  Trie.rec (motive := fun _ => Nat → α) (fun _ => d)
    (fun v _ _ io ie n =>
      Nat.rec (motive := fun _ => α) v (fun n _ =>
        Nat.rec (motive := fun _ => α) (io (Nat.div n 2)) (fun _ _ => ie (Nat.div n 2)) (Nat.mod n 2)) n) t

@[inline] noncomputable def cond' {α : Type} (b : Bool) (t e : α) : α :=
  Bool.rec (motive := fun _ => α) e t b

/-- Add a force into a list sorted by label. -/
noncomputable def ins (l xp xn yp yn : Nat) (es : EL) : EL :=
  EL.rec (motive := fun _ => EL) (.cons l xp xn yp yn .nil)
    (fun l' a b c d t ih =>
      cond' (Nat.beq l l')
        (force (Nat.add xp a) fun xp => force (Nat.add xn b) fun xn =>
         force (Nat.add yp c) fun yp => force (Nat.add yn d) fun yn => .cons l xp xn yp yn t)
        (cond' (Nat.ble l l') (.cons l xp xn yp yn (.cons l' a b c d t))
          (.cons l' a b c d ih))) es

noncomputable def insRow (M : Nat) (r : EL) : EL → EL :=
  EL.rec (motive := fun _ => EL → EL) (fun acc => acc)
    (fun l a b c d _ ih acc =>
      force (Nat.mul M a) fun a => force (Nat.mul M b) fun b =>
      force (Nat.mul M c) fun c => force (Nat.mul M d) fun d => ih (ins l a b c d acc)) r

/-- Points as `(xp, xn, yp, yn)`. -/
inductive PL where
  | nil : PL
  | cons (xp xn yp yn : Nat) (t : PL) : PL

@[inline] def adiff (a b : Nat) : Nat := Nat.add (Nat.sub a b) (Nat.sub b a)

noncomputable def near (D2 a b c d a' b' c' d' : Nat) : Bool :=
  force (adiff (Nat.add a b') (Nat.add a' b)) fun x =>
  force (adiff (Nat.add c d') (Nat.add c' d)) fun y =>
  Nat.ble (Nat.add (Nat.mul x x) (Nat.mul y y)) D2

noncomputable def allNear (D2 a b c d : Nat) (ps : PL) : Bool :=
  PL.rec (motive := fun _ => Bool) true
    (fun a' b' c' d' _ ih => cond' (near D2 a b c d a' b' c' d') ih false) ps

noncomputable def pairs (D2 : Nat) (ps : PL) : Bool :=
  PL.rec (motive := fun _ => Bool) true
    (fun a b c d t ih => cond' (allNear D2 a b c d t) ih false) ps

/-- Partial sums at every cut position in `[lo, hi]`. -/
noncomputable def cuts (lo hi : Nat) (es : EL) : Nat → Nat → Nat → Nat → PL :=
  EL.rec (motive := fun _ => Nat → Nat → Nat → Nat → PL)
    (fun x y z w => .cons x y z w .nil)
    (fun l a b c d _ ih x y z w =>
      cond' (Nat.ble hi l) (.cons x y z w .nil)
        (force (Nat.add x a) fun x' => force (Nat.add y b) fun y' =>
         force (Nat.add z c) fun z' => force (Nat.add w d) fun w' =>
         cond' (Nat.ble lo l) (.cons x y z w (ih x' y' z' w')) (ih x' y' z' w'))) es

noncomputable def at0 {α : Type} (l : Nat) (es : EL) (k : Nat → Nat → Nat → Nat → α) : α :=
  EL.rec (motive := fun _ => α) (k 0 0 0 0)
    (fun l' a b c d _ ih => cond' (Nat.beq l l') (k a b c d) ih) es

structure Tab where
  D : Nat
  D2 : Nat
  nz : Nat
  n : Nat
  dir : Trie (Nat × Nat × Nat × Nat)
  esc : Trie (IRow × IRow)

noncomputable def nth {α : Type} (d : α) (A : List α) : Nat → α :=
  List.rec (motive := fun _ => Nat → α) (fun _ => d)
    (fun a _ ih n => Nat.rec (motive := fun _ => α) a (fun n _ => ih n) n) A

noncomputable def decE (A : List IRow) (n : Nat) :
    Nat → EL → Nat → (Nat → EL → Nat → Bool) → Bool :=
  Nat.rec (motive := fun _ => Nat → EL → Nat → (Nat → EL → Nat → Bool) → Bool)
    (fun w acc B k => k w acc B)
    (fun _ ih w acc B k =>
      IRow.rec (motive := fun _ => Bool) (fun g h =>
        force (Nat.mod (Nat.div w 32) 70368744177664) fun M =>
        force (Nat.div w 2251799813685248) fun w =>
        force (Nat.add B (Nat.mul M h)) fun B =>
        ih w (insRow M g acc) B k) (nth ⟨.nil, 0⟩ A (Nat.mod w 32))) n

noncomputable def decS (T : Trie (Nat × Nat × Nat × Nat)) (n : Nat) : Nat → EL → EL :=
  Nat.rec (motive := fun _ => Nat → EL → EL) (fun _ acc => acc)
    (fun _ ih w acc =>
      force (Nat.mod (Nat.mod w 128) 93) fun d =>
      force (Nat.mod (Nat.mod (Nat.div w 128) 128) 93) fun P =>
      force (Nat.mod (Nat.div w 16384) 1125899906842624) fun N =>
      force (Nat.div w 18446744073709551616) fun w =>
      Prod.rec (motive := fun _ => EL) (fun a u => Prod.rec (motive := fun _ => EL) (fun b u =>
        Prod.rec (motive := fun _ => EL) (fun c d' =>
          force (Nat.mul N a) fun a => force (Nat.mul N b) fun b =>
          force (Nat.mul N c) fun c => force (Nat.mul N d') fun d' =>
          ih w (ins d a b c d' (ins P b a d' c acc))) u) u) (T.get (0, 0, 0, 0) d)) n

noncomputable def leafOK (T : Tab) (A : List IRow) (pl ph ql qh : Nat) (w : Nat) : Bool :=
  Tab.rec (motive := fun _ => Bool) (fun D D2 nz _ dir _ =>
    decE A (Nat.mod w 8) (Nat.div w 576460752303423488) .nil 0 fun w' acc B =>
    cond' (Nat.ble D B)
      (force (Nat.mul (Nat.mod (Nat.div w 512) 1125899906842624) nz) fun n0 =>
       (fun acc =>
        cond' (pairs D2 (cuts (Nat.add 48 ql) 93 acc 0 0 0 0))
        (cond' (pairs D2 (cuts 3 (Nat.add 3 ph) acc 0 0 0 0))
        (at0 0 acc fun a b c d =>
          cond' (allNear D2 a b c d (cuts 48 (Nat.add 48 qh) acc 0 0 0 0))
          (at0 2 acc fun a' b' c' d' =>
            allNear D2 (Nat.add a a') (Nat.add b b') (Nat.add c c') (Nat.add d d')
              (cuts (Nat.add 3 pl) 48 acc 0 0 0 0)) false) false) false)
        (decS dir (Nat.mod (Nat.div w 8) 64) w' (ins 0 0 n0 0 0 (ins 1 n0 0 0 0 acc)))) false) T

inductive Obs where
  | nil : Obs
  | cons (A : List IRow) (pl ph ql qh : Nat) (t : Obs) : Obs

/-- Preorder token stream against a stack of obligations. -/
noncomputable def run (T : Tab) (ts : List Nat) : Obs → Bool :=
  List.rec (motive := fun _ => Obs → Bool)
    (fun st => Obs.rec (motive := fun _ => Bool) true (fun _ _ _ _ _ _ _ => false) st)
    (fun t _ ih st => Obs.rec (motive := fun _ => Bool) false (fun A pl ph ql qh st _ =>
      force (Nat.div t 4) fun v =>
      Nat.rec (motive := fun _ => Bool) (cond' (leafOK T A pl ph ql qh v) (ih st) false) (fun k _ =>
      Nat.rec (motive := fun _ => Bool)
        (cond' (Nat.ble (Nat.succ v) T.n)
          (Prod.rec (motive := fun _ => Bool) (fun e0 e1 =>
            ih (.cons (e0 :: A) pl ph ql qh (.cons (e1 :: A) pl ph ql qh st)))
            (T.esc.get (⟨.nil, 0⟩, ⟨.nil, 0⟩) v)) false) (fun k _ =>
      Nat.rec (motive := fun _ => Bool)
        (ih (.cons A pl v ql qh (.cons A (Nat.succ v) ph ql qh st)))
        (fun _ _ => ih (.cons A pl ph ql v (.cons A pl ph (Nat.succ v) qh st))) k) k)
      (Nat.mod t 4)) st) ts

end MoserWorm.UpperBound.Fast
