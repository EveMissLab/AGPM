import MoserWorm.UpperBound.Fast.Sound

/-! # Soundness of the token stream, the tables, and the final theorem -/

noncomputable section
namespace MoserWorm.UpperBound.Fast
open Finset Certificate

theorem leafOK_eq (T : Tab) (A : List IRow) (pl ph ql qh w : ℕ) :
    leafOK T A pl ph ql qh w =
      decE A (w % 8) (w / 576460752303423488) .nil 0 fun w' acc B =>
        cond' (Nat.ble T.D B)
          ((fun acc =>
            cond' (pairs T.D2 (cuts (48 + ql) 93 acc 0 0 0 0))
            (cond' (pairs T.D2 (cuts 3 (3 + ph) acc 0 0 0 0))
            (at0 0 acc fun a b c d =>
              cond' (allNear T.D2 a b c d (cuts 48 (48 + qh) acc 0 0 0 0))
              (at0 2 acc fun a' b' c' d' =>
                allNear T.D2 (a + a') (b + b') (c + c') (d + d')
                  (cuts (3 + pl) 48 acc 0 0 0 0)) false) false) false)
            (decS T.dir (w / 8 % 64) w'
              (ins 0 0 (w / 512 % 1125899906842624 * T.nz) 0 0
                (ins 1 (w / 512 % 1125899906842624 * T.nz) 0 0 0 acc)))) false := by
  have h : leafOK T A pl ph ql qh w =
    decE A (Nat.mod w 8) (Nat.div w 576460752303423488) .nil 0 fun w' acc B =>
    cond' (Nat.ble T.D B)
      (force (Nat.mul (Nat.mod (Nat.div w 512) 1125899906842624) T.nz) fun n0 =>
       (fun acc =>
        cond' (pairs T.D2 (cuts (Nat.add 48 ql) 93 acc 0 0 0 0))
        (cond' (pairs T.D2 (cuts 3 (Nat.add 3 ph) acc 0 0 0 0))
        (at0 0 acc fun a b c d =>
          cond' (allNear T.D2 a b c d (cuts 48 (Nat.add 48 qh) acc 0 0 0 0))
          (at0 2 acc fun a' b' c' d' =>
            allNear T.D2 (Nat.add a a') (Nat.add b b') (Nat.add c c') (Nat.add d d')
              (cuts (Nat.add 3 pl) 48 acc 0 0 0 0)) false) false) false)
        (decS T.dir (Nat.mod (Nat.div w 8) 64) w'
          (ins 0 0 n0 0 0 (ins 1 n0 0 0 0 acc)))) false := by
    cases T; rfl
  rw [h]
  simp only [force_eq]
  rfl

/-- The table data are exact and refer to the label table `L`. -/
structure DirsOK (L : LabelTables) (T : Tab) : Prop where
  D_pos : 0 < T.D
  D2_eq : T.D2 = T.D * T.D
  dir : ∀ d < 93, DirOK L d (T.dir.get (0, 0, 0, 0) d)
  unit : ∀ d < 93, qnorm2 (L.normalOf d) = 1

/-- No uncovered compact set has a contact path of length at most one whose
splits lie in the rectangle and whose contacts satisfy the escape rows `A`. -/
def Good (L : LabelTables) (A : List IRow) (pl ph ql qh : ℕ) : Prop :=
  ∀ (C : Set Plane) (v : ℕ → Plane) (m : ℕ) (model : ContactModel L C v m),
    IsCompact C → C.Nonempty → (¬ ∃ g : Plane ≃ᵢ Plane, g '' C ⊆ Kquad) →
    (∑ j ∈ range m, dist (v j) (v (j + 1))) ≤ 1 →
    pl ≤ model.p → model.p ≤ ph → ql ≤ model.q → model.q ≤ qh →
    (∀ e ∈ A, Holds e (fun l => v (model.rank l))) → False

theorem leafOK_good {L : LabelTables} (hR : L.kR = 45) (hL : L.kL = 45) {T : Tab}
    (hT : DirsOK L T) {A : List IRow} {pl ph ql qh w : ℕ}
    (h : leafOK T A pl ph ql qh w = true) : Good L A pl ph ql qh := by
  intro C v m model hC hne _ hlen hp1 hp2 hq1 hq2 hA
  have hn : L.nLab = 93 := by simp [LabelTables.nLab, hR, hL]
  rw [leafOK_eq] at h
  obtain ⟨w', acc0, B, hI, h⟩ := decE_sound hA _ _ _ _ _ (inv_nil _) h
  rw [cond'_and] at h
  obtain ⟨hB, h⟩ := h
  have hB := Nat.le_of_ble_eq_true hB
  set n0 := w / 512 % 1125899906842624 * T.nz with hn0
  have hI1 : Inv (fun l => v (model.rank l))
      (ins 0 0 n0 0 0 (ins 1 n0 0 0 0 acc0)) B := by
    refine ⟨ins_lab (by norm_num) (ins_lab (by norm_num) hI.lab),
      ins_srt (ins_srt hI.srt), ?_, ?_⟩
    · rw [ins_psm, ins_psm, hI.zero]; simp [ev]
    · rw [ins_phi, ins_phi, ← add_assoc]
      refine hI.low.add ?_
      have hf := mul_le_mul_of_nonneg_left model.floor_order (Nat.cast_nonneg (α := ℝ) n0)
      simp only [ip, ev]
      push_cast
      linarith
  have hI2 := decS_sound hn hT.dir hC model.contacts (w / 8 % 64) w' _ _ hI1
  set acc := decS T.dir (w / 8 % 64) w' (ins 0 0 n0 0 0 (ins 1 n0 0 0 0 acc0)) with hacc
  change cond' _ _ false = true at h
  rw [cond'_and, cond'_and] at h
  obtain ⟨hA1, hB1, h⟩ := h
  obtain ⟨a, b, c, d, he, hv0⟩ := at0_sound 0 (fun a b c d =>
    cond' (allNear T.D2 a b c d (cuts 48 (48 + qh) acc 0 0 0 0))
      (at0 2 acc fun a' b' c' d' =>
        allNear T.D2 (a + a') (b + b') (c + c') (d + d')
          (cuts (3 + pl) 48 acc 0 0 0 0)) false) acc hI2.srt
  rw [he, cond'_and] at h
  obtain ⟨hC1, h⟩ := h
  obtain ⟨a', b', c', d', he', hv2⟩ := at0_sound 2 (fun a' b' c' d' =>
    allNear T.D2 (a + a') (b + b') (c + c') (d + d')
      (cuts (3 + pl) 48 acc 0 0 0 0)) acc hI2.srt
  rw [he'] at h
  have hm : ∀ {lo hi n : ℕ}, lo ≤ n → n ≤ hi →
      (cuts lo hi acc 0 0 0 0).Mem (acc.psm n) := by
    intro lo hi n h1 h2
    simpa using cuts_mem h1 h2 acc 0 0 0 0 hI2.srt
  rw [hT.D2_eq] at hA1 hB1 hC1 h
  refine forces_contradiction hR hL v m model hlen hT.D_pos hB hI2 hp1 hp2 hq1 hq2
    ?_ ?_ ?_ ?_
  · exact fun i j hi1 hi2 hj1 hj2 => pairs_sound hA1 (hm hi1 hi2) (hm hj1 hj2)
  · exact fun i j hi1 hi2 hj1 hj2 => pairs_sound hB1 (hm hi1 hi2) (hm hj1 hj2)
  · intro i hi1 hi2
    rw [← hv0]; exact allNear_sound hC1 (hm hi1 hi2)
  · intro i hi1 hi2
    rw [← hv0, ← hv2, ← ev_add]; exact allNear_sound h (hm hi1 hi2)

/-! ### Tree nodes -/

theorem Good.splitP {L : LabelTables} {A : List IRow} {pl ph ql qh : ℕ} (c : ℕ)
    (h1 : Good L A pl c ql qh) (h2 : Good L A (c + 1) ph ql qh) :
    Good L A pl ph ql qh := by
  intro C v m model hC hne hmiss hlen hp1 hp2 hq1 hq2 hA
  rcases Nat.lt_or_ge c model.p with h | h
  · exact h2 C v m model hC hne hmiss hlen h hp2 hq1 hq2 hA
  · exact h1 C v m model hC hne hmiss hlen hp1 h hq1 hq2 hA

theorem Good.splitQ {L : LabelTables} {A : List IRow} {pl ph ql qh : ℕ} (c : ℕ)
    (h1 : Good L A pl ph ql c) (h2 : Good L A pl ph (c + 1) qh) :
    Good L A pl ph ql qh := by
  intro C v m model hC hne hmiss hlen hp1 hp2 hq1 hq2 hA
  rcases Nat.lt_or_ge c model.q with h | h
  · exact h2 C v m model hC hne hmiss hlen hp1 hp2 h hq2 hA
  · exact h1 C v m model hC hne hmiss hlen hp1 hp2 hq1 h hA

/-- One of the two rows of a placement holds for every uncovered compact set. -/
def PlOK (L : LabelTables) (e : IRow × IRow) : Prop :=
  ∀ (C : Set Plane) (z : ℕ → Plane), IsCompact C → C.Nonempty →
    (¬ ∃ g : Plane ≃ᵢ Plane, g '' C ⊆ Kquad) → ContactData L C z →
    Holds e.1 z ∨ Holds e.2 z

theorem Good.place {L : LabelTables} {A : List IRow} {pl ph ql qh : ℕ}
    {e : IRow × IRow} (he : PlOK L e)
    (h1 : Good L (e.1 :: A) pl ph ql qh) (h2 : Good L (e.2 :: A) pl ph ql qh) :
    Good L A pl ph ql qh := by
  intro C v m model hC hne hmiss hlen hp1 hp2 hq1 hq2 hA
  rcases he C _ hC hne hmiss model.contacts with h | h
  · exact h1 C v m model hC hne hmiss hlen hp1 hp2 hq1 hq2 (by simpa using ⟨h, hA⟩)
  · exact h2 C v m model hC hne hmiss hlen hp1 hp2 hq1 hq2 (by simpa using ⟨h, hA⟩)

/-- All table data used by the token stream. -/
structure TabOK (L : LabelTables) (T : Tab) : Prop extends DirsOK L T where
  kR : L.kR = 45
  kL : L.kL = 45
  esc : ∀ i < T.n, PlOK L (T.esc.get (⟨.nil, 0⟩, ⟨.nil, 0⟩) i)

def Obs.AllGood (L : LabelTables) : Obs → Prop
  | .nil => True
  | .cons A pl ph ql qh t => Good L A pl ph ql qh ∧ t.AllGood L

theorem run_cons (T : Tab) (t : ℕ) (ts : List ℕ) (A : List IRow) (pl ph ql qh : ℕ)
    (st : Obs) :
    run T (t :: ts) (.cons A pl ph ql qh st) =
      match t % 4 with
      | 0 => cond' (leafOK T A pl ph ql qh (t / 4)) (run T ts st) false
      | 1 => cond' (Nat.ble (t / 4 + 1) T.n)
          (run T ts (.cons ((T.esc.get (⟨.nil, 0⟩, ⟨.nil, 0⟩) (t / 4)).1 :: A) pl ph ql qh
            (.cons ((T.esc.get (⟨.nil, 0⟩, ⟨.nil, 0⟩) (t / 4)).2 :: A) pl ph ql qh st))) false
      | 2 => run T ts (.cons A pl (t / 4) ql qh (.cons A (t / 4 + 1) ph ql qh st))
      | _ => run T ts (.cons A pl ph ql (t / 4) (.cons A pl ph (t / 4 + 1) qh st)) := by
  have h : run T (t :: ts) (.cons A pl ph ql qh st) =
      force (Nat.div t 4) fun v =>
      Nat.rec (motive := fun _ => Bool)
        (cond' (leafOK T A pl ph ql qh v) (run T ts st) false) (fun k _ =>
      Nat.rec (motive := fun _ => Bool)
        (cond' (Nat.ble (Nat.succ v) T.n)
          (Prod.rec (motive := fun _ => Bool) (fun e0 e1 =>
            run T ts (.cons (e0 :: A) pl ph ql qh (.cons (e1 :: A) pl ph ql qh st)))
            (T.esc.get (⟨.nil, 0⟩, ⟨.nil, 0⟩) v)) false) (fun k _ =>
      Nat.rec (motive := fun _ => Bool)
        (run T ts (.cons A pl v ql qh (.cons A (Nat.succ v) ph ql qh st)))
        (fun _ _ => run T ts (.cons A pl ph ql v (.cons A pl ph (Nat.succ v) qh st))) k) k)
      (Nat.mod t 4) := rfl
  rw [h, force_eq]
  change Nat.rec (motive := fun _ => Bool) _ _ (t % 4) = _
  generalize t % 4 = r
  rcases r with _ | _ | _ | k
  · rfl
  · rfl
  · rfl
  · rfl

theorem run_sound {L : LabelTables} {T : Tab} (hT : TabOK L T) : ∀ (ts : List ℕ) (st : Obs),
    run T ts st = true → st.AllGood L
  | [], .nil, _ => trivial
  | [], .cons .., h => by cases (show false = true from h)
  | _ :: _, .nil, _ => trivial
  | t :: ts, .cons A pl ph ql qh st, h => by
    rw [run_cons] at h
    split at h
    · rw [cond'_and] at h
      exact ⟨leafOK_good hT.kR hT.kL hT.toDirsOK h.1, run_sound hT ts st h.2⟩
    · rw [cond'_and] at h
      obtain ⟨h1, h2, h3⟩ := run_sound hT ts _ h.2
      exact ⟨Good.place (hT.esc _ (Nat.le_of_ble_eq_true h.1)) h1 h2, h3⟩
    · obtain ⟨h1, h2, h3⟩ := run_sound hT ts _ h
      exact ⟨Good.splitP _ h1 h2, h3⟩
    · obtain ⟨h1, h2, h3⟩ := run_sound hT ts _ h
      exact ⟨Good.splitQ _ h1 h2, h3⟩

theorem run_good {L : LabelTables} {T : Tab} (hT : TabOK L T) {ts : List ℕ}
    {A : List IRow} {pl ph ql qh : ℕ}
    (h : run T ts (.cons A pl ph ql qh .nil) = true) : Good L A pl ph ql qh :=
  (run_sound hT ts _ h).1

/-! ### Checking the tables -/

/-- Exact check that a table direction is a positive multiple of a normal. -/
def dirCheck (L : LabelTables) (d : ℕ) (u : ℕ × ℕ × ℕ × ℕ) : Bool :=
  let w := L.normalOf d
  let x : ℚ := (u.1 : ℚ) - u.2.1
  let y : ℚ := (u.2.2.1 : ℚ) - u.2.2.2
  let s := x * w.1 + y * w.2
  decide (0 < s) && (x == s * w.1) && (y == s * w.2)

theorem dirCheck_sound {L : LabelTables} {d : ℕ} {u : ℕ × ℕ × ℕ × ℕ}
    (h : dirCheck L d u = true) : DirOK L d u := by
  simp only [dirCheck, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at h
  obtain ⟨⟨h1, h2⟩, h3⟩ := h
  refine ⟨_, Rat.cast_pos.mpr h1, ?_, ?_⟩
  · simp only [ev]; exact_mod_cast h2
  · simp only [ev]; exact_mod_cast h3

/-- An entry is a nonnegative multiple of the table direction of its label. -/
def entCheck (D : Trie (ℕ × ℕ × ℕ × ℕ)) (l a b c d : ℕ) : Bool :=
  let u := D.get (0, 0, 0, 0) l
  let x : ℤ := (a : ℤ) - b
  let y : ℤ := (c : ℤ) - d
  let p : ℤ := (u.1 : ℤ) - u.2.1
  let q : ℤ := (u.2.2.1 : ℤ) - u.2.2.2
  decide (l < 93) && (x * q == y * p) && decide (0 ≤ x * p + y * q)

theorem entCheck_sound {L : LabelTables} (hn : L.nLab = 93) {T : Tab} (hT : DirsOK L T)
    {l a b c d : ℕ} (h : entCheck T.dir l a b c d = true) :
    l < 93 ∧ ∀ (C : Set Plane) (z : ℕ → Plane), IsCompact C → ContactData L C z →
      ∀ x ∈ C, ip (ev a b c d) x ≤ ip (ev a b c d) (z l) := by
  simp only [entCheck, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at h
  obtain ⟨⟨hl, h1⟩, h2⟩ := h
  refine ⟨hl, fun C z hC hz x hx => ?_⟩
  obtain ⟨s, hs, hp, hq⟩ := hT.dir l hl
  have hsup := le_support hC hx (qPlane (L.normalOf l))
  rw [← hz.supp l (hn ▸ hl), inner_qPlane, inner_qPlane] at hsup
  simp only [ev] at hp hq
  set w := L.normalOf l
  have h1' : (((a : ℤ) - b : ℤ) : ℝ) * (s * w.2) = (((c : ℤ) - d : ℤ) : ℝ) * (s * w.1) := by
    rw [← hp, ← hq]; exact_mod_cast h1
  have h2' : (0 : ℝ) ≤ (((a : ℤ) - b : ℤ) : ℝ) * (s * w.1) +
      (((c : ℤ) - d : ℤ) : ℝ) * (s * w.2) := by
    rw [← hp, ← hq]; exact_mod_cast h2
  simp only [ip, ev]
  set X : ℝ := (((a : ℤ) - b : ℤ) : ℝ)
  set Y : ℝ := (((c : ℤ) - d : ℤ) : ℝ)
  have e1 : X * w.2 = Y * w.1 := by
    have : s * (X * w.2 - Y * w.1) = 0 := by linear_combination h1'
    rcases mul_eq_zero.mp this with h | h
    · exact absurd h hs.ne'
    · linarith
  have e2 : 0 ≤ X * w.1 + Y * w.2 := by
    have : 0 ≤ s * (X * w.1 + Y * w.2) := by linarith
    exact nonneg_of_mul_nonneg_right this hs
  have hw : (0 : ℝ) < (w.1 : ℝ) ^ 2 + (w.2 : ℝ) ^ 2 := by
    have hu : (w.1 : ℝ) * w.1 + (w.2 : ℝ) * w.2 = 1 := by
      exact_mod_cast hT.unit l hl
    nlinarith
  have hd : 0 ≤ (w.1 : ℝ) * ((z l).re - x.re) + (w.2 : ℝ) * ((z l).im - x.im) := by linarith
  have key : ((w.1 : ℝ) ^ 2 + (w.2 : ℝ) ^ 2) *
      (X * ((z l).re - x.re) + Y * ((z l).im - x.im)) =
      (X * w.1 + Y * w.2) *
        ((w.1 : ℝ) * ((z l).re - x.re) + (w.2 : ℝ) * ((z l).im - x.im)) := by
    linear_combination ((w.2 : ℝ) * ((z l).re - x.re) - (w.1 : ℝ) * ((z l).im - x.im)) * e1
  have hnn : 0 ≤ X * ((z l).re - x.re) + Y * ((z l).im - x.im) := by
    have := mul_nonneg e2 hd
    rw [← key] at this
    exact nonneg_of_mul_nonneg_right this hw
  linarith

/-- Two entries add up to `s` times the rational vector `u`. -/
def sideCheck (a b c d a' b' c' d' : ℕ) (s : ℚ) (u : Q2) : Bool :=
  ((a : ℚ) - b + ((a' : ℚ) - b') == s * u.1) && ((c : ℚ) - d + ((c' : ℚ) - d') == s * u.2)

theorem sideCheck_ip {a b c d a' b' c' d' : ℕ} {s : ℚ} {u : Q2}
    (h : sideCheck a b c d a' b' c' d' s u = true) (x : Plane) :
    ip (ev a b c d) x + ip (ev a' b' c' d') x = s * inner ℝ (qPlane u) x := by
  simp only [sideCheck, Bool.and_eq_true, beq_iff_eq] at h
  have h1 : ((a : ℝ) - b + ((a' : ℝ) - b')) = s * u.1 := by exact_mod_cast h.1
  have h2 : ((c : ℝ) - d + ((c' : ℝ) - d')) = s * u.2 := by exact_mod_cast h.2
  rw [inner_qPlane]
  simp only [ip, ev]
  push_cast
  linear_combination x.re * h1 + x.im * h2

/-- Exact check of an escape row against the rotated normals. -/
def rowCheck (D : Trie (ℕ × ℕ × ℕ × ℕ)) (M : QMat) (r : Fin 2) (j : Fin 4) (e : IRow) : Bool :=
  match e with
  | ⟨.cons l0 a0 b0 c0 d0 (.cons l0' a0' b0' c0' d0'
      (.cons l1 a1 b1 c1 d1 (.cons l1' a1' b1' c1' d1'
      (.cons l2 a2 b2 c2 d2 (.cons l2' a2' b2' c2' d2' .nil))))), h⟩ =>
    let s : ℚ := h / Dray r
    entCheck D l0 a0 b0 c0 d0 && entCheck D l0' a0' b0' c0' d0' &&
    entCheck D l1 a1 b1 c1 d1 && entCheck D l1' a1' b1' c1' d1' &&
    entCheck D l2 a2 b2 c2 d2 && entCheck D l2' a2' b2' c2' d2' &&
    sideCheck a0 b0 c0 d0 a0' b0' c0' d0' (s * ray r 0) (mApply M (nLit 0)) &&
    sideCheck a1 b1 c1 d1 a1' b1' c1' d1' (s * ray r 1) (mApply M (nLit 1)) &&
    sideCheck a2 b2 c2 d2 a2' b2' c2' d2' (s * ray r j) (mApply M (nLit j)) &&
    Nat.beq (a0 + a0' + a1 + a1' + a2 + a2') (b0 + b0' + b1 + b1' + b2 + b2') &&
    Nat.beq (c0 + c0' + c1 + c1' + c2 + c2') (d0 + d0' + d1 + d1' + d2 + d2') &&
    decide (0 < h)
  | _ => false

theorem Dray_pos (r : Fin 2) : 0 < Dray r := by
  fin_cases r <;> decide +kernel

theorem rowCheck_sound {L : LabelTables} (hn : L.nLab = 93) {T : Tab} (hT : DirsOK L T)
    {M : QMat} {r : Fin 2} {j : Fin 4} {e : IRow} (h : rowCheck T.dir M r j e = true)
    {C : Set Plane} {z : ℕ → Plane} (hC : IsCompact C) (hne : C.Nonempty)
    (hz : ContactData L C z)
    (hesc : (Dray r : ℝ) < (ray r 0 : ℝ) * support C (qPlane (mApply M (nLit 0))) +
      (ray r 1 : ℝ) * support C (qPlane (mApply M (nLit 1))) +
      (ray r j : ℝ) * support C (qPlane (mApply M (nLit j)))) : Holds e z := by
  unfold rowCheck at h
  split at h
  case h_2 => cases h
  case h_1 l0 a0 b0 c0 d0 l0' a0' b0' c0' d0' l1 a1 b1 c1 d1 l1' a1' b1' c1' d1'
      l2 a2 b2 c2 d2 l2' a2' b2' c2' d2' h' =>
    simp only [Bool.and_eq_true, decide_eq_true_eq] at h
    obtain ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨p0, p0'⟩, p1⟩, p1'⟩, p2⟩, p2'⟩, s0⟩, s1⟩, s2⟩, t1⟩, t2⟩, hpos⟩ := h
    obtain ⟨k0, g0⟩ := entCheck_sound hn hT p0
    obtain ⟨k0', g0'⟩ := entCheck_sound hn hT p0'
    obtain ⟨k1, g1⟩ := entCheck_sound hn hT p1
    obtain ⟨k1', g1'⟩ := entCheck_sound hn hT p1'
    obtain ⟨k2, g2⟩ := entCheck_sound hn hT p2
    obtain ⟨k2', g2'⟩ := entCheck_sound hn hT p2'
    have t1 := Nat.eq_of_beq_eq_true t1
    have t2 := Nat.eq_of_beq_eq_true t2
    refine ⟨⟨k0, k0', k1, k1', k2, k2', trivial⟩, ?_, Or.inl ?_⟩
    · simp only [EL.psm, if_pos k0, if_pos k0', if_pos k1, if_pos k1', if_pos k2, if_pos k2']
      ext
      · simp only [ev, Prod.fst_add, Prod.fst_zero]; omega
      · simp only [ev, Prod.snd_add, Prod.snd_zero]; omega
    · obtain ⟨x0, hx0, e0⟩ := support_attained hC hne (qPlane (mApply M (nLit 0)))
      obtain ⟨x1, hx1, e1⟩ := support_attained hC hne (qPlane (mApply M (nLit 1)))
      obtain ⟨x2, hx2, e2⟩ := support_attained hC hne (qPlane (mApply M (nLit j)))
      have q0 := sideCheck_ip s0 x0
      have q1 := sideCheck_ip s1 x1
      have q2 := sideCheck_ip s2 x2
      rw [e0] at q0; rw [e1] at q1; rw [e2] at q2
      have u0 := g0 C z hC hz x0 hx0
      have u0' := g0' C z hC hz x0 hx0
      have u1 := g1 C z hC hz x1 hx1
      have u1' := g1' C z hC hz x1 hx1
      have u2 := g2 C z hC hz x2 hx2
      have u2' := g2' C z hC hz x2 hx2
      have hDr : (0 : ℝ) < (Dray r : ℝ) := by exact_mod_cast Dray_pos r
      have hs : (0 : ℝ) < ((h' / Dray r : ℚ) : ℝ) := by
        push_cast; exact div_pos (by exact_mod_cast hpos) hDr
      have hs' : ((h' / Dray r : ℚ) : ℝ) * (Dray r : ℝ) = h' := by
        push_cast; field_simp
      have hm := mul_lt_mul_of_pos_left hesc hs
      rw [hs'] at hm
      simp only [EL.phi]
      push_cast at q0 q1 q2 hm ⊢
      linarith

/-- Exact check of one placement. -/
def plCheck (D : Trie (ℕ × ℕ × ℕ × ℕ)) (M : QMat) (e : IRow × IRow) : Bool :=
  isOrtho M && rowCheck D M 0 2 e.1 && rowCheck D M 1 3 e.2

theorem plCheck_sound {L : LabelTables} (hn : L.nLab = 93) {T : Tab} (hT : DirsOK L T)
    {M : QMat} {e : IRow × IRow} (h : plCheck T.dir M e = true) : PlOK L e := by
  simp only [plCheck, Bool.and_eq_true] at h
  obtain ⟨⟨hM, h1⟩, h2⟩ := h
  intro C z hC hne hmiss hz
  obtain ⟨r, hr⟩ := Kquad_escape_matrix hC hne hmiss M hM
  rw [Fin.sum_univ_four] at hr
  fin_cases r
  · left
    refine rowCheck_sound hn hT h1 hC hne hz ?_
    simpa [ray, rayA] using hr
  · right
    refine rowCheck_sound hn hT h2 hC hne hz ?_
    simpa [ray, rayB] using hr

/-! ### The covering theorem -/

/-- The root obligation gives universal coverage by the quadrilateral. -/
theorem universalCover_of_good {L : LabelTables} (hOK : labelsOK L = true)
    (hR : L.kR = 45) (hL : L.kL = 45) (h : Good L [] 0 45 0 45) :
    IsConvexUniversalCover Kquad := by
  refine ⟨convex_Kquad, fun γ hγ => ?_⟩
  by_contra hmiss
  obtain ⟨W⟩ := normalized_witness_exists isCompact_Kquad convex_Kquad
    Kquad_containsUnitSegment hγ hmiss
  obtain ⟨model⟩ := contactModel_exists W L hOK
  have hC : IsCompact (convexHull ℝ W.vertices) := W.finite.isCompact_convexHull ℝ
  have hne : (convexHull ℝ W.vertices).Nonempty :=
    ⟨W.path.vertex 0, subset_convexHull ℝ _ (W.path.range_eq.subset (Set.mem_range_self 0))⟩
  exact h _ _ _ model hC hne W.uncovered W.length_le (Nat.zero_le _)
    (hR ▸ model.p_le) (Nat.zero_le _) (hL ▸ model.q_le) (by simp)

end MoserWorm.UpperBound.Fast
