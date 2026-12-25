import MoserWorm.UpperBound.Main

/-! Run with `lake env lean scripts/FlatStatement.lean`. -/

open MeasureTheory Set

/-- The final statement with every project definition unfolded to Mathlib. -/
theorem flat :
    ∃ K : Set ℂ, Convex ℝ K ∧
      K = convexHull ℝ {(0 : ℂ), ⟨8346382/10793159, 0⟩,
        ⟨498656083491775/1085646563957501, 1252021835811085/4342586255830004⟩,
        ⟨-345524394004/3704085257661, 1724352710615/3292520229032⟩} ∧
      volume K = ENNReal.ofReal
        (170277969807089389964278243951869835 / 694445221935278681073460733286937584) ∧
      ∀ γ : ℝ → ℂ, ContinuousOn γ (Icc 0 1) → eVariationOn γ (Icc 0 1) = 1 →
        ∃ g : ℂ ≃ᵢ ℂ, g '' (γ '' Icc 0 1) ⊆ K := by
  refine ⟨MoserWorm.UpperBound.Kquad, MoserWorm.q02452_isConvexUniversalCover.1, ?_,
    MoserWorm.q02452_volume, fun γ h1 h2 => MoserWorm.q02452_isConvexUniversalCover.2 γ ⟨h1, h2⟩⟩
  rw [MoserWorm.UpperBound.Kquad_eq_hull]
  congr 1
  ext z
  simp only [mem_range, Fin.exists_fin_succ, mem_insert_iff, mem_singleton_iff]
  simp [MoserWorm.UpperBound.vtx, MoserWorm.UpperBound.qPlane, MoserWorm.UpperBound.vK, eq_comm]
  rfl

#print axioms flat
#print axioms MoserWorm.q02452_isConvexUniversalCover
#print axioms MoserWorm.optimalArea_lt
#check @MoserWorm.optimalArea_le_q02452
#print MoserWorm.optimalArea
#print MoserWorm.coverAreas
#print MoserWorm.IsConvexUniversalCover
#print MoserWorm.IsUniversalCover
#print MoserWorm.IsUnitArc
#print MoserWorm.Covers
