import MoserWorm.UpperBound.Certificate.GeometricSound
import MoserWorm.UpperBound.Fast.Checker

/-! # Soundness of the fast checker -/

noncomputable section
namespace MoserWorm.UpperBound.Fast
open Finset Certificate

/-! ### Unfolding the strict combinators -/

@[simp] theorem force_eq {α : Type} (n : ℕ) (f : ℕ → α) : force n f = f n := by
  cases n <;> rfl

theorem cond'_and {b t : Bool} : cond' b t false = true ↔ b = true ∧ t = true := by
  cases b <;> simp [cond']

theorem cond'_beq {α : Type} (a b : ℕ) (t e : α) :
    cond' (Nat.beq a b) t e = if a = b then t else e := by
  cases h : Nat.beq a b
  · rw [if_neg (Nat.ne_of_beq_eq_false h)]; rfl
  · rw [if_pos (Nat.eq_of_beq_eq_true h)]; rfl

theorem cond'_ble {α : Type} (a b : ℕ) (t e : α) :
    cond' (Nat.ble a b) t e = if a ≤ b then t else e := by
  cases h : Nat.ble a b
  · rw [if_neg (fun hle => by rw [Nat.ble_eq_true_of_le hle] at h; cases h)]; rfl
  · rw [if_pos (Nat.le_of_ble_eq_true h)]; rfl

/-! ### Integer forces -/

/-- The signed vector denoted by four naturals. -/
def ev (a b c d : ℕ) : ℤ × ℤ := ((a : ℤ) - b, (c : ℤ) - d)

/-- Pairing of an integer force with a point. -/
def ip (u : ℤ × ℤ) (w : Plane) : ℝ := (u.1 : ℝ) * w.re + (u.2 : ℝ) * w.im

@[simp] theorem ip_zero (w : Plane) : ip 0 w = 0 := by simp [ip]
theorem ip_add (u v : ℤ × ℤ) (w : Plane) : ip (u + v) w = ip u w + ip v w := by
  simp only [ip, Prod.fst_add, Prod.snd_add]; push_cast; ring
theorem ip_smul (m : ℤ) (u : ℤ × ℤ) (w : Plane) : ip (m • u) w = m * ip u w := by
  simp only [ip, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]; push_cast; ring
theorem ev_add (a b c d a' b' c' d' : ℕ) :
    ev (a + a') (b + b') (c + c') (d + d') = ev a b c d + ev a' b' c' d' := by
  simp only [ev, Prod.mk_add_mk]; push_cast; ext <;> simp <;> ring
theorem ev_mul (M a b c d : ℕ) :
    ev (M * a) (M * b) (M * c) (M * d) = (M : ℤ) • ev a b c d := by
  simp only [ev, Prod.smul_mk, smul_eq_mul]; push_cast; ext <;> simp <;> ring
theorem ev_swap (a b c d : ℕ) : ev b a d c = -ev a b c d := by
  simp [ev]
@[simp] theorem ev_zero : ev 0 0 0 0 = 0 := by simp [ev]

namespace EL

/-- Total force at a label. -/
def val : EL → ℕ → ℤ × ℤ
  | .nil, _ => 0
  | .cons l a b c d t, n => (if l = n then ev a b c d else 0) + t.val n

/-- Total force of the labels below `n`. -/
def psm : EL → ℕ → ℤ × ℤ
  | .nil, _ => 0
  | .cons l a b c d t, n => (if l < n then ev a b c d else 0) + t.psm n

/-- Value of the force functional at a contact assignment. -/
def phi (z : ℕ → Plane) : EL → ℝ
  | .nil => 0
  | .cons l a b c d t => ip (ev a b c d) (z l) + t.phi z

def Lab : EL → Prop
  | .nil => True
  | .cons l _ _ _ _ t => l < 93 ∧ t.Lab

def Above (m : ℕ) : EL → Prop
  | .nil => True
  | .cons l _ _ _ _ t => m ≤ l ∧ t.Above m

def Srt : EL → Prop
  | .nil => True
  | .cons l _ _ _ _ t => t.Above (l + 1) ∧ t.Srt

theorem Above.mono {m m' : ℕ} (h : m' ≤ m) : ∀ {es : EL}, es.Above m → es.Above m'
  | .nil, _ => trivial
  | .cons _ _ _ _ _ _, ⟨h1, h2⟩ => ⟨h.trans h1, h2.mono h⟩

theorem psm_above {m n : ℕ} (h : n ≤ m) : ∀ {es : EL}, es.Above m → es.psm n = 0
  | .nil, _ => rfl
  | .cons l _ _ _ _ _, ⟨h1, h2⟩ => by
    rw [psm, if_neg (by omega), psm_above h h2, add_zero]

theorem val_above {n : ℕ} : ∀ {es : EL}, es.Above (n + 1) → es.val n = 0
  | .nil, _ => rfl
  | .cons l _ _ _ _ _, ⟨h1, h2⟩ => by
    rw [val, if_neg (by omega), val_above h2, add_zero]

theorem psm_eq_sum (es : EL) (n : ℕ) : es.psm n = ∑ i ∈ range n, es.val i := by
  induction es with
  | nil => simp [psm, val]
  | cons l a b c d t ih =>
    simp only [psm, val, sum_add_distrib, ← ih]
    congr 1
    by_cases h : l < n
    · rw [if_pos h, sum_ite_eq, if_pos (mem_range.mpr h)]
    · rw [if_neg h, sum_ite_eq, if_neg (fun hm => h (mem_range.mp hm))]

theorem phi_eq_sum (z : ℕ → Plane) (es : EL) (h : es.Lab) :
    es.phi z = ∑ l ∈ range 93, ip (es.val l) (z l) := by
  induction es with
  | nil => simp [phi, val]
  | cons l a b c d t ih =>
    simp only [phi, val, ip_add, sum_add_distrib, ← ih h.2]
    congr 1
    rw [sum_eq_single l]
    · simp
    · intro i _ hi; rw [if_neg (fun e => hi e.symm)]; simp
    · intro hl; exact absurd (mem_range.mpr h.1) hl

end EL

/-! ### Insertion -/

private theorem ins_unfold (l xp xn yp yn l' a b c d : ℕ) (t : EL) :
    ins l xp xn yp yn (.cons l' a b c d t) =
      cond' (Nat.beq l l')
        (force (Nat.add xp a) fun xp => force (Nat.add xn b) fun xn =>
         force (Nat.add yp c) fun yp => force (Nat.add yn d) fun yn => .cons l xp xn yp yn t)
        (cond' (Nat.ble l l') (.cons l xp xn yp yn (.cons l' a b c d t))
          (.cons l' a b c d (ins l xp xn yp yn t))) := rfl

theorem ins_cons (l xp xn yp yn l' a b c d : ℕ) (t : EL) :
    ins l xp xn yp yn (.cons l' a b c d t) =
      if l = l' then .cons l (xp + a) (xn + b) (yp + c) (yn + d) t
      else if l ≤ l' then .cons l xp xn yp yn (.cons l' a b c d t)
      else .cons l' a b c d (ins l xp xn yp yn t) := by
  rw [← cond'_ble, ← cond'_beq, ins_unfold]
  simp only [force_eq]
  rfl

theorem ins_psm (l a b c d : ℕ) (es : EL) (n : ℕ) :
    (ins l a b c d es).psm n = (if l < n then ev a b c d else 0) + es.psm n := by
  induction es with
  | nil => rfl
  | cons l' a' b' c' d' t ih =>
    rw [ins_cons]
    by_cases h1 : l = l'
    · subst h1
      rw [if_pos rfl]
      by_cases h2 : l < n
      · simp only [EL.psm, if_pos h2, ev_add, add_assoc]
      · simp only [EL.psm, if_neg h2, zero_add]
    · rw [if_neg h1]
      by_cases h2 : l ≤ l'
      · rw [if_pos h2]; rfl
      · rw [if_neg h2, EL.psm, ih, EL.psm]
        exact add_left_comm _ _ _

theorem ins_phi (z : ℕ → Plane) (l a b c d : ℕ) (es : EL) :
    (ins l a b c d es).phi z = ip (ev a b c d) (z l) + es.phi z := by
  induction es with
  | nil => rfl
  | cons l' a' b' c' d' t ih =>
    rw [ins_cons]
    split_ifs with h1 h2
    · subst h1; simp only [EL.phi, ev_add, ip_add]; ring
    · rfl
    · simp only [EL.phi, ih]; ring

theorem ins_lab {l a b c d : ℕ} (hl : l < 93) : ∀ {es : EL}, es.Lab →
    (ins l a b c d es).Lab
  | .nil, _ => ⟨hl, trivial⟩
  | .cons l' a' b' c' d' t, h => by
    rw [ins_cons]
    split_ifs
    · exact ⟨hl, h.2⟩
    · exact ⟨hl, h⟩
    · exact ⟨h.1, ins_lab hl h.2⟩

theorem ins_above {m l a b c d : ℕ} (hl : m ≤ l) : ∀ {es : EL}, es.Above m →
    (ins l a b c d es).Above m
  | .nil, _ => ⟨hl, trivial⟩
  | .cons l' a' b' c' d' t, h => by
    rw [ins_cons]
    split_ifs
    · exact ⟨hl, h.2⟩
    · exact ⟨hl, h⟩
    · exact ⟨h.1, ins_above hl h.2⟩

theorem ins_srt {l a b c d : ℕ} : ∀ {es : EL}, es.Srt → (ins l a b c d es).Srt
  | .nil, _ => ⟨trivial, trivial⟩
  | .cons l' a' b' c' d' t, h => by
    rw [ins_cons]
    split_ifs with h1 h2
    · subst h1; exact h
    · exact ⟨⟨by omega, h.1.mono (by omega)⟩, h⟩
    · exact ⟨ins_above (by omega) h.1, ins_srt h.2⟩

theorem insRow_cons (M l a b c d : ℕ) (t acc : EL) :
    insRow M (.cons l a b c d t) acc =
      insRow M t (ins l (M * a) (M * b) (M * c) (M * d) acc) := by
  have h : insRow M (.cons l a b c d t) acc =
      force (Nat.mul M a) fun a => force (Nat.mul M b) fun b =>
      force (Nat.mul M c) fun c => force (Nat.mul M d) fun d =>
        insRow M t (ins l a b c d acc) := rfl
  rw [h]
  simp only [force_eq]
  rfl

/-! ### The accumulator invariant -/

/-- A strict lower bound, or the trivial one. -/
def Lower (B : ℕ) (x : ℝ) : Prop := (B : ℝ) < x ∨ (B = 0 ∧ 0 ≤ x)

theorem Lower.nonneg {B : ℕ} {x : ℝ} (h : Lower B x) : 0 ≤ x := by
  rcases h with h | h
  · exact le_trans (Nat.cast_nonneg B) h.le
  · exact h.2

theorem Lower.add {B : ℕ} {x y : ℝ} (h : Lower B x) (hy : 0 ≤ y) : Lower B (y + x) := by
  rcases h with h | h
  · left; linarith
  · right; exact ⟨h.1, by linarith [h.2]⟩

theorem Lower.addMul {B h M : ℕ} {x y : ℝ} (hx : Lower B x) (hy : Lower h y) :
    Lower (B + M * h) (M * y + x) := by
  rcases Nat.eq_zero_or_pos M with rfl | hM
  · simpa using hx
  have hM' : (0 : ℝ) < M := by exact_mod_cast hM
  rcases hy with hy | ⟨rfl, hy⟩
  · left
    push_cast
    have h1 := mul_lt_mul_of_pos_left hy hM'
    have h2 : (B : ℝ) ≤ x := by
      rcases hx with hx | ⟨rfl, hx⟩
      · exact hx.le
      · simpa using hx
    linarith
  · simpa using hx.add (mul_nonneg hM'.le hy)

/-- An escape row that holds at the contacts `z`. -/
def Holds (e : IRow) (z : ℕ → Plane) : Prop :=
  e.g.Lab ∧ e.g.psm 93 = 0 ∧ Lower e.h (e.g.phi z)

theorem holds_default (z : ℕ → Plane) : Holds ⟨.nil, 0⟩ z :=
  ⟨trivial, rfl, Or.inr ⟨rfl, le_rfl⟩⟩

structure Inv (z : ℕ → Plane) (acc : EL) (B : ℕ) : Prop where
  lab : acc.Lab
  srt : acc.Srt
  zero : acc.psm 93 = 0
  low : Lower B (acc.phi z)

theorem inv_nil (z : ℕ → Plane) : Inv z .nil 0 :=
  ⟨trivial, trivial, rfl, Or.inr ⟨rfl, le_rfl⟩⟩

theorem insRow_facts (z : ℕ → Plane) (M : ℕ) : ∀ (r acc : EL), r.Lab →
    acc.Lab → acc.Srt →
    (insRow M r acc).Lab ∧ (insRow M r acc).Srt ∧
      (∀ n, (insRow M r acc).psm n = (M : ℤ) • r.psm n + acc.psm n) ∧
      (insRow M r acc).phi z = M * r.phi z + acc.phi z
  | .nil, acc, _, h1, h2 => by
    refine ⟨h1, h2, fun n => ?_, ?_⟩
    · change acc.psm n = _; simp [EL.psm]
    · change acc.phi z = _; simp [EL.phi]
  | .cons l a b c d t, acc, hr, h1, h2 => by
    rw [insRow_cons]
    obtain ⟨g1, g2, g3, g4⟩ := insRow_facts z M t
      (ins l (M * a) (M * b) (M * c) (M * d) acc) hr.2 (ins_lab hr.1 h1) (ins_srt h2)
    refine ⟨g1, g2, fun n => ?_, ?_⟩
    · rw [g3, ins_psm, ev_mul, EL.psm]
      split_ifs <;> simp only [smul_add, smul_zero] <;> abel
    · rw [g4, ins_phi, ev_mul, ip_smul, EL.phi]
      push_cast; ring

theorem Inv.row {z : ℕ → Plane} {acc : EL} {B : ℕ} (h : Inv z acc B) {e : IRow}
    (he : Holds e z) (M : ℕ) : Inv z (insRow M e.g acc) (B + M * e.h) := by
  obtain ⟨g1, g2, g3, g4⟩ := insRow_facts z M e.g acc he.1 h.lab h.srt
  refine ⟨g1, g2, ?_, ?_⟩
  · rw [g3, he.2.1, h.zero]; simp
  · rw [g4]; exact h.low.addMul he.2.2

/-- Move a force from label `P` to label `l`. -/
theorem Inv.move {z : ℕ → Plane} {acc : EL} {B : ℕ} (h : Inv z acc B)
    {l P a b c d : ℕ} (hl : l < 93) (hP : P < 93)
    (hge : ip (ev a b c d) (z P) ≤ ip (ev a b c d) (z l)) :
    Inv z (ins l a b c d (ins P b a d c acc)) B := by
  refine ⟨ins_lab hl (ins_lab hP h.lab), ins_srt (ins_srt h.srt), ?_, ?_⟩
  · rw [ins_psm, ins_psm, if_pos hl, if_pos hP, h.zero, ev_swap]; simp
  · rw [ins_phi, ins_phi, ev_swap a b c d, ← add_assoc]
    refine h.low.add ?_
    have : ip (-ev a b c d) (z P) = -ip (ev a b c d) (z P) := by
      have := ip_smul (-1) (ev a b c d) (z P)
      simpa using this
    rw [this]; linarith

/-! ### Decoding a leaf -/

theorem nth_mem {α : Type} (d : α) : ∀ (A : List α) (i : ℕ),
    nth d A i = d ∨ nth d A i ∈ A
  | [], _ => Or.inl rfl
  | a :: _, 0 => Or.inr (List.mem_cons_self (a := a))
  | _ :: A, i + 1 => (nth_mem d A i).imp id (List.mem_cons_of_mem _)

theorem decE_succ (A : List IRow) (n w : ℕ) (acc : EL) (B : ℕ)
    (k : ℕ → EL → ℕ → Bool) :
    decE A (n + 1) w acc B k =
      decE A n (w / 2251799813685248)
        (insRow (w / 32 % 70368744177664) (nth ⟨.nil, 0⟩ A (w % 32)).g acc)
        (B + w / 32 % 70368744177664 * (nth ⟨.nil, 0⟩ A (w % 32)).h) k := by
  have h : decE A (n + 1) w acc B k =
      force (Nat.mod (Nat.div w 32) 70368744177664) fun M =>
      force (Nat.div w 2251799813685248) fun w' =>
      force (Nat.add B (Nat.mul M (nth ⟨.nil, 0⟩ A (Nat.mod w 32)).h)) fun B =>
      decE A n w' (insRow M (nth ⟨.nil, 0⟩ A (Nat.mod w 32)).g acc) B k := rfl
  rw [h]
  simp only [force_eq]
  rfl

theorem decE_sound {z : ℕ → Plane} {A : List IRow} (hA : ∀ e ∈ A, Holds e z)
    (k : ℕ → EL → ℕ → Bool) : ∀ (n w : ℕ) (acc : EL) (B : ℕ), Inv z acc B →
    decE A n w acc B k = true →
    ∃ w' acc' B', Inv z acc' B' ∧ k w' acc' B' = true
  | 0, w, acc, B, h, hk => ⟨w, acc, B, h, hk⟩
  | n + 1, w, acc, B, h, hk => by
    rw [decE_succ] at hk
    refine decE_sound hA k n _ _ _ (h.row ?_ _) hk
    rcases nth_mem (⟨.nil, 0⟩ : IRow) A (w % 32) with he | he
    · rw [he]; exact holds_default z
    · exact hA _ he

/-- A table direction is a positive multiple of the label normal. -/
def DirOK (T : LabelTables) (d : ℕ) (u : ℕ × ℕ × ℕ × ℕ) : Prop :=
  ∃ s : ℝ, 0 < s ∧ ((ev u.1 u.2.1 u.2.2.1 u.2.2.2).1 : ℝ) = s * (T.normalOf d).1 ∧
    ((ev u.1 u.2.1 u.2.2.1 u.2.2.2).2 : ℝ) = s * (T.normalOf d).2

theorem inner_qPlane (u : Q2) (w : Plane) :
    (inner ℝ (qPlane u) w : ℝ) = (u.1 : ℝ) * w.re + (u.2 : ℝ) * w.im := by
  rw [inner_plane]; rfl

theorem dir_ge {T : LabelTables} {C : Set Plane} (hC : IsCompact C) {z : ℕ → Plane}
    (hz : ContactData T C z) {d P : ℕ} (hd : d < T.nLab) (hP : P < T.nLab)
    {u : ℕ × ℕ × ℕ × ℕ} (hu : DirOK T d u) :
    ip (ev u.1 u.2.1 u.2.2.1 u.2.2.2) (z P) ≤ ip (ev u.1 u.2.1 u.2.2.1 u.2.2.2) (z d) := by
  obtain ⟨s, hs, h1, h2⟩ := hu
  have h := le_support hC (hz.mem P hP) (qPlane (T.normalOf d))
  rw [← hz.supp d hd, inner_qPlane, inner_qPlane] at h
  have h' := mul_le_mul_of_nonneg_left h hs.le
  simp only [ip, h1, h2]
  linarith

theorem decS_succ (D : Trie (ℕ × ℕ × ℕ × ℕ)) (n w : ℕ) (acc : EL) :
    decS D (n + 1) w acc =
      (fun (N d P : ℕ) (u : ℕ × ℕ × ℕ × ℕ) =>
        decS D n (w / 18446744073709551616)
          (ins d (N * u.1) (N * u.2.1) (N * u.2.2.1) (N * u.2.2.2)
            (ins P (N * u.2.1) (N * u.1) (N * u.2.2.2) (N * u.2.2.1) acc)))
        (w / 16384 % 1125899906842624) (w % 128 % 93) (w / 128 % 128 % 93)
        (D.get (0, 0, 0, 0) (w % 128 % 93)) := by
  have h : decS D (n + 1) w acc =
      force (Nat.mod (Nat.mod w 128) 93) fun d =>
      force (Nat.mod (Nat.mod (Nat.div w 128) 128) 93) fun P =>
      force (Nat.mod (Nat.div w 16384) 1125899906842624) fun N =>
      force (Nat.div w 18446744073709551616) fun w =>
      Prod.rec (motive := fun _ => EL) (fun a u => Prod.rec (motive := fun _ => EL) (fun b u =>
        Prod.rec (motive := fun _ => EL) (fun c d' =>
          force (Nat.mul N a) fun a => force (Nat.mul N b) fun b =>
          force (Nat.mul N c) fun c => force (Nat.mul N d') fun d' =>
          decS D n w (ins d a b c d' (ins P b a d' c acc))) u) u) (D.get (0, 0, 0, 0) d) := rfl
  rw [h]
  simp only [force_eq]
  rfl

theorem decS_sound {T : LabelTables} (hT : T.nLab = 93) {D : Trie (ℕ × ℕ × ℕ × ℕ)}
    (hD : ∀ d < 93, DirOK T d (D.get (0, 0, 0, 0) d)) {C : Set Plane}
    (hC : IsCompact C) {z : ℕ → Plane} (hz : ContactData T C z) :
    ∀ (n w : ℕ) (acc : EL) (B : ℕ), Inv z acc B → Inv z (decS D n w acc) B
  | 0, _, _, _, h => h
  | n + 1, w, acc, B, h => by
    rw [decS_succ]
    have h1 : w % 128 % 93 < 93 := Nat.mod_lt _ (by norm_num)
    have h2 : w / 128 % 128 % 93 < 93 := Nat.mod_lt _ (by norm_num)
    refine decS_sound hT hD hC hz n _ _ _ (h.move h1 h2 ?_)
    have hg := dir_ge hC hz (by rw [hT]; exact h1) (by rw [hT]; exact h2) (hD _ h1)
    rw [ev_mul, ip_smul, ip_smul]
    exact mul_le_mul_of_nonneg_left hg (by positivity)

/-! ### Cut points and distances -/

def sqn (u : ℤ × ℤ) : ℤ := u.1 ^ 2 + u.2 ^ 2

theorem sqn_neg (u : ℤ × ℤ) : sqn (-u) = sqn u := by simp [sqn]

def PL.Mem (u : ℤ × ℤ) : PL → Prop
  | .nil => False
  | .cons a b c d t => u = ev a b c d ∨ t.Mem u

theorem adiff_sq (a b : ℕ) : ((adiff a b : ℕ) : ℤ) * (adiff a b : ℕ) = ((a : ℤ) - b) ^ 2 := by
  have h : adiff a b = (a - b) + (b - a) := rfl
  rw [h]
  rcases le_total a b with hab | hab
  · rw [Nat.sub_eq_zero_of_le hab, zero_add]; push_cast [hab]; ring
  · rw [Nat.sub_eq_zero_of_le hab, add_zero]; push_cast [hab]; ring

theorem near_sound {D2 a b c d a' b' c' d' : ℕ}
    (h : near D2 a b c d a' b' c' d' = true) :
    sqn (ev a b c d - ev a' b' c' d') ≤ D2 := by
  unfold near at h
  simp only [force_eq] at h
  have h := Nat.le_of_ble_eq_true h
  change adiff (a + b') (a' + b) * adiff (a + b') (a' + b) +
    adiff (c + d') (c' + d) * adiff (c + d') (c' + d) ≤ D2 at h
  have h' : ((adiff (a + b') (a' + b) * adiff (a + b') (a' + b) +
    adiff (c + d') (c' + d) * adiff (c + d') (c' + d) : ℕ) : ℤ) ≤ D2 := by exact_mod_cast h
  push_cast at h'
  rw [adiff_sq, adiff_sq] at h'
  refine le_trans (le_of_eq ?_) h'
  simp only [sqn, ev, Prod.mk_sub_mk]
  push_cast; ring

theorem allNear_sound {D2 a b c d : ℕ} {u : ℤ × ℤ} : ∀ {ps : PL},
    allNear D2 a b c d ps = true → ps.Mem u → sqn (ev a b c d - u) ≤ D2
  | .nil, _, hu => hu.elim
  | .cons a' b' c' d' t, h, hu => by
    change cond' _ (allNear D2 a b c d t) false = true at h
    rw [cond'_and] at h
    rcases hu with rfl | hu
    · exact near_sound h.1
    · exact allNear_sound h.2 hu

theorem pairs_sound {D2 : ℕ} {u v : ℤ × ℤ} : ∀ {ps : PL}, pairs D2 ps = true →
    ps.Mem u → ps.Mem v → sqn (u - v) ≤ D2
  | .nil, _, hu, _ => hu.elim
  | .cons a b c d t, h, hu, hv => by
    change cond' _ (pairs D2 t) false = true at h
    rw [cond'_and] at h
    rcases hu with rfl | hu <;> rcases hv with rfl | hv
    · simp [sqn]
    · exact allNear_sound h.1 hv
    · rw [← sqn_neg, neg_sub]; exact allNear_sound h.1 hu
    · exact pairs_sound h.2 hu hv

theorem cuts_cons (lo hi l a b c d : ℕ) (t : EL) (x y z w : ℕ) :
    cuts lo hi (.cons l a b c d t) x y z w =
      if hi ≤ l then .cons x y z w .nil
      else if lo ≤ l then .cons x y z w (cuts lo hi t (x + a) (y + b) (z + c) (w + d))
      else cuts lo hi t (x + a) (y + b) (z + c) (w + d) := by
  have h : cuts lo hi (.cons l a b c d t) x y z w =
      cond' (Nat.ble hi l) (.cons x y z w .nil)
        (force (Nat.add x a) fun x' => force (Nat.add y b) fun y' =>
         force (Nat.add z c) fun z' => force (Nat.add w d) fun w' =>
         cond' (Nat.ble lo l) (.cons x y z w (cuts lo hi t x' y' z' w'))
          (cuts lo hi t x' y' z' w')) := rfl
  rw [← cond'_ble, ← cond'_ble, h]
  simp only [force_eq]
  rfl

theorem cuts_mem {lo hi n : ℕ} (h1 : lo ≤ n) (h2 : n ≤ hi) : ∀ (es : EL) (x y z w : ℕ),
    es.Srt → (cuts lo hi es x y z w).Mem (ev x y z w + es.psm n)
  | .nil, x, y, z, w, _ => Or.inl (by simp [EL.psm])
  | .cons l a b c d t, x, y, z, w, hs => by
    rw [cuts_cons]
    have hab : t.Above l := hs.1.mono (Nat.le_succ l)
    by_cases hn : n ≤ l
    · have h0 : (EL.cons l a b c d t).psm n = 0 := EL.psm_above hn ⟨le_rfl, hab⟩
      rw [h0, add_zero]
      split_ifs with h3 h4
      · exact Or.inl rfl
      · exact Or.inl rfl
      · omega
    · have hstep : ev x y z w + (EL.cons l a b c d t).psm n =
          ev (x + a) (y + b) (z + c) (w + d) + t.psm n := by
        rw [EL.psm, if_pos (by omega), ev_add, add_assoc]
      rw [hstep, if_neg (by omega)]
      split_ifs
      · exact Or.inr (cuts_mem h1 h2 t _ _ _ _ hs.2)
      · exact cuts_mem h1 h2 t _ _ _ _ hs.2

theorem at0_sound {α : Type} (l : ℕ) (k : ℕ → ℕ → ℕ → ℕ → α) : ∀ (es : EL), es.Srt →
    ∃ a b c d, at0 l es k = k a b c d ∧ ev a b c d = es.val l
  | .nil, _ => ⟨0, 0, 0, 0, rfl, by simp [EL.val]⟩
  | .cons l' a b c d t, hs => by
    have he : at0 l (.cons l' a b c d t) k = if l = l' then k a b c d else at0 l t k := by
      rw [← cond'_beq]; rfl
    rw [he]
    split_ifs with h
    · subst h
      exact ⟨a, b, c, d, rfl, by rw [EL.val, if_pos rfl, EL.val_above hs.1, add_zero]⟩
    · obtain ⟨a', b', c', d', h1, h2⟩ := at0_sound l k t hs.2
      exact ⟨a', b', c', d', h1, by rw [h2, EL.val, if_neg (fun e => h e.symm), zero_add]⟩

/-! ### From integer forces to a contradiction -/

/-- The normalized rational force. -/
def frc (D : ℕ) (es : EL) (l : ℕ) : Q2 :=
  (((es.val l).1 : ℚ) / D, ((es.val l).2 : ℚ) / D)

theorem psum_frc (D : ℕ) (es : EL) (n : ℕ) :
    psum (frc D es) n = (((es.psm n).1 : ℚ) / D, ((es.psm n).2 : ℚ) / D) := by
  induction n with
  | zero => simp [EL.psm_eq_sum]; rfl
  | succ n ih =>
    rw [psum_succ, ih, EL.psm_eq_sum, EL.psm_eq_sum, sum_range_succ, frc]
    ext <;> simp [add_div]

theorem psum_shift (g : ℕ → Q2) (o n : ℕ) :
    psum (fun i => g (o + i)) n = psum g (o + n) - psum g o := by
  induction n with
  | zero => simp
  | succ n ih => rw [psum_succ, ih, ← add_assoc, psum_succ]; abel

theorem qnorm2_scaled {D : ℕ} (hD : 0 < D) {u : ℤ × ℤ} (h : sqn u ≤ (D * D : ℕ)) :
    qnorm2 ((u.1 : ℚ) / D, (u.2 : ℚ) / D) ≤ 1 := by
  have hD' : (0 : ℚ) < D := by exact_mod_cast hD
  have h' : (u.1 : ℚ) ^ 2 + (u.2 : ℚ) ^ 2 ≤ D * D := by exact_mod_cast h
  have he : qnorm2 ((u.1 : ℚ) / D, (u.2 : ℚ) / D) =
      ((u.1 : ℚ) ^ 2 + (u.2 : ℚ) ^ 2) / (D * D) := by
    simp only [qnorm2]; field_simp
  rw [he, div_le_one (by positivity)]
  exact h'

theorem forces_contradiction {T : LabelTables} (hR : T.kR = 45) (hL : T.kL = 45)
    {C : Set Plane} (v : ℕ → Plane) (m : ℕ) (model : ContactModel T C v m)
    (hlen : (∑ j ∈ range m, dist (v j) (v (j + 1))) ≤ 1) {D : ℕ} (hD : 0 < D)
    {es : EL} {B : ℕ} (hB : D ≤ B) (hI : Inv (fun l => v (model.rank l)) es B)
    {pl ph ql qh : ℕ} (hp1 : pl ≤ model.p) (hp2 : model.p ≤ ph)
    (hq1 : ql ≤ model.q) (hq2 : model.q ≤ qh)
    (h1 : ∀ i j, 48 + ql ≤ i → i ≤ 93 → 48 + ql ≤ j → j ≤ 93 →
      sqn (es.psm i - es.psm j) ≤ (D * D : ℕ))
    (h2 : ∀ i j, 3 ≤ i → i ≤ 3 + ph → 3 ≤ j → j ≤ 3 + ph →
      sqn (es.psm i - es.psm j) ≤ (D * D : ℕ))
    (h3 : ∀ i, 48 ≤ i → i ≤ 48 + qh → sqn (es.val 0 - es.psm i) ≤ (D * D : ℕ))
    (h4 : ∀ i, 3 + pl ≤ i → i ≤ 48 →
      sqn (es.val 0 + es.val 2 - es.psm i) ≤ (D * D : ℕ)) : False := by
  have hD' : (0 : ℝ) < D := by exact_mod_cast hD
  have hn : T.nLab = 93 := by simp [LabelTables.nLab, hR, hL]
  have hzero : ((List.range T.nLab).map (frc D es)).sum = 0 := by
    change psum (frc D es) T.nLab = 0
    rw [hn, psum_frc, hI.zero]; simp
  have hfam : ∀ S, PrefixFamily T model.p model.q S →
      ‖∑ l ∈ S, qPlane (frc D es l)‖ ≤ 1 := by
    intro S hS
    have hp := model.p_le
    have hq := model.q_le
    refine family_force_bound T (frc D es) (model.p, model.p, model.q, model.q)
      model.p model.q ⟨le_rfl, le_rfl⟩ ⟨le_rfl, le_rfl⟩ hp hq ?_ ?_ ?_ ?_ hS
    · intro a b ha hab hb
      change model.q ≤ a at ha
      have := qnorm2_scaled hD (h1 (48 + (b + 1)) (48 + a)
        (by omega) (by omega) (by omega) (by omega))
      rw [hR, psum_shift, psum_shift, psum_frc, psum_frc, psum_frc]
      convert this using 2
      ext <;> simp <;> ring
    · intro j hj
      change j ≤ min model.q T.kL at hj
      have hj' : j ≤ model.q := le_trans hj (min_le_left _ _)
      have := qnorm2_scaled hD (h3 (48 + j) (by omega) (by omega))
      rw [hR, hL, psum_shift, psum_shift, psum_frc, psum_frc, psum_frc]
      change qnorm2 (_ + frc D es 0) ≤ 1
      have hz : es.psm (3 + 45 + 45) = 0 := hI.zero
      rw [hz]
      convert this using 2
      ext <;> simp [frc] <;> ring
    · intro j hj1 hj2
      change model.p ≤ j at hj1
      have := qnorm2_scaled hD (h4 (3 + j) (by omega) (by omega))
      rw [psum_shift, psum_frc, psum_frc]
      have hs : es.psm 3 = es.val 0 + es.val 1 + es.val 2 := by
        rw [EL.psm_eq_sum]; simp [sum_range_succ]
      rw [hs]
      have hneg : qnorm2 (frc D es 1 +
          ((((es.psm (3 + j)).1 : ℚ) / D, ((es.psm (3 + j)).2 : ℚ) / D) -
            (((es.val 0 + es.val 1 + es.val 2).1 : ℚ) / D,
              ((es.val 0 + es.val 1 + es.val 2).2 : ℚ) / D))) =
          qnorm2 (((es.val 0 + es.val 2 - es.psm (3 + j)).1 : ℚ) / D,
            ((es.val 0 + es.val 2 - es.psm (3 + j)).2 : ℚ) / D) := by
        simp only [qnorm2, frc, Prod.fst_add, Prod.snd_add, Prod.fst_sub, Prod.snd_sub]
        push_cast; ring
      rw [hneg]; exact this
    · intro a b hab hb _
      change b ≤ model.p at hb
      have := qnorm2_scaled hD (h2 (3 + b) (3 + a)
        (by omega) (by omega) (by omega) (by omega))
      rw [psum_shift, psum_shift, psum_frc, psum_frc, psum_frc]
      convert this using 2
      ext <;> simp <;> ring
  have hle := prefix_functional_le_length T (frc D es) model.rank v m model.p model.q
    model.rank_le hzero model.prefixes hfam
  have hphi := EL.phi_eq_sum (fun l => v (model.rank l)) es hI.lab
  have heq : (∑ l ∈ range T.nLab, inner ℝ (qPlane (frc D es l)) (v (model.rank l)) : ℝ) =
      es.phi (fun l => v (model.rank l)) / D := by
    rw [hphi, hn, div_eq_mul_inv, sum_mul]
    refine sum_congr rfl fun l _ => ?_
    rw [inner_qPlane]
    simp only [frc, ip]
    push_cast; ring
  rw [heq] at hle
  have hlow : (D : ℝ) < es.phi (fun l => v (model.rank l)) := by
    rcases hI.low with h | h
    · exact lt_of_le_of_lt (by exact_mod_cast hB) h
    · omega
  have := (one_lt_div hD').mpr hlow
  linarith

end MoserWorm.UpperBound.Fast
