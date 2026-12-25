import MoserWorm.UpperBound.Fast.Generated.Rows0
import MoserWorm.UpperBound.Fast.Generated.Rows1

set_option maxRecDepth 1000000
set_option linter.all false

noncomputable section
namespace MoserWorm.UpperBound.Fast.Generated
open Certificate

theorem labels : labelsOK L = true := by decide +kernel

theorem dirs0 : (List.range 93).all (fun d => dirCheck L d (tab.dir.get (0, 0, 0, 0) d) &&
    decide (qnorm2 (L.normalOf d) = 1)) = true := by decide +kernel

theorem dirsOK : DirsOK L tab := by
  have h := List.all_eq_true.mp dirs0
  simp only [List.mem_range, Bool.and_eq_true, decide_eq_true_eq] at h
  exact ⟨by decide +kernel, by decide +kernel, fun d hd => dirCheck_sound (h d hd).1, fun d hd => (h d hd).2⟩

theorem prOK (m : ℕ) (hm : m < 561) : PlOK L (pr m) := by
  have key : ∀ a c : ℕ, (List.range' a c).all (fun m => plCheck tab.dir (mat m) (pr m)) = true →
      a ≤ m → m < a + c → PlOK L (pr m) := fun a c h h1 h2 =>
    plCheck_sound rfl dirsOK (List.all_eq_true.mp h m (List.mem_range'_1.mpr ⟨h1, h2⟩))
  by_cases h0 : m < 33
  · exact key 0 33 r0 (by omega) (by omega)
  by_cases h1 : m < 66
  · exact key 33 33 r1 (by omega) (by omega)
  by_cases h2 : m < 99
  · exact key 66 33 r2 (by omega) (by omega)
  by_cases h3 : m < 132
  · exact key 99 33 r3 (by omega) (by omega)
  by_cases h4 : m < 165
  · exact key 132 33 r4 (by omega) (by omega)
  by_cases h5 : m < 198
  · exact key 165 33 r5 (by omega) (by omega)
  by_cases h6 : m < 231
  · exact key 198 33 r6 (by omega) (by omega)
  by_cases h7 : m < 264
  · exact key 231 33 r7 (by omega) (by omega)
  by_cases h8 : m < 297
  · exact key 264 33 r8 (by omega) (by omega)
  by_cases h9 : m < 330
  · exact key 297 33 r9 (by omega) (by omega)
  by_cases h10 : m < 363
  · exact key 330 33 r10 (by omega) (by omega)
  by_cases h11 : m < 396
  · exact key 363 33 r11 (by omega) (by omega)
  by_cases h12 : m < 429
  · exact key 396 33 r12 (by omega) (by omega)
  by_cases h13 : m < 462
  · exact key 429 33 r13 (by omega) (by omega)
  by_cases h14 : m < 495
  · exact key 462 33 r14 (by omega) (by omega)
  by_cases h15 : m < 528
  · exact key 495 33 r15 (by omega) (by omega)
  by_cases h16 : m < 561
  · exact key 528 33 r16 (by omega) (by omega)
  omega

theorem tabOK : TabOK L tab where
  toDirsOK := dirsOK
  kR := rfl
  kL := rfl
  esc := fun m hm => prOK m hm

end MoserWorm.UpperBound.Fast.Generated
