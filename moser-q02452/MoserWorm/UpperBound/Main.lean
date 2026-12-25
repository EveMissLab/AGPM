import MoserWorm.Common.Audit
import MoserWorm.UpperBound.Fast.Generated.Assembly

/-! # A convex quadrilateral universal cover of area less than 0.24520001

The quadrilateral `Kquad` is the intersection of the four half-planes in
`Certificate.Spec` (`tLit`, `hLit`); `areaK` is its exact rational area. -/

open MeasureTheory

namespace MoserWorm

open UpperBound UpperBound.Certificate

/-- Every arc of length one fits in the quadrilateral, up to congruence. -/
theorem q02452_isConvexUniversalCover : IsConvexUniversalCover Kquad :=
  Fast.universalCover_of_good Fast.Generated.labels rfl rfl Fast.Generated.root

theorem q02452_volume :
    volume Kquad = ENNReal.ofReal
      (170277969807089389964278243951869835 / 694445221935278681073460733286937584) := by
  rw [volume_Kquad, areaK]
  norm_num

/-- The least area of a convex universal cover for unit arcs is at most
`0.245200002...`. -/
theorem optimalArea_le_q02452 :
    optimalArea ≤ ENNReal.ofReal
      (170277969807089389964278243951869835 / 694445221935278681073460733286937584) :=
  q02452_volume ▸ optimalArea_le q02452_isConvexUniversalCover

/-- Decimal form. -/
theorem optimalArea_lt : optimalArea < ENNReal.ofReal 0.24520001 :=
  lt_of_le_of_lt optimalArea_le_q02452
    ((ENNReal.ofReal_lt_ofReal_iff (by norm_num)).mpr (by norm_num))

end MoserWorm

audit_axioms MoserWorm.q02452_isConvexUniversalCover MoserWorm.q02452_volume
  MoserWorm.optimalArea_le_q02452 MoserWorm.optimalArea_lt
