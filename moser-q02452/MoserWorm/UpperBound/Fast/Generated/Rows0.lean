import MoserWorm.UpperBound.Fast.Tree
import MoserWorm.UpperBound.Fast.Generated.Labels

set_option maxRecDepth 1000000
set_option linter.all false

noncomputable section
namespace MoserWorm.UpperBound.Fast.Generated
open Certificate

theorem r0 : (List.range' 0 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r2 : (List.range' 66 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r4 : (List.range' 132 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r6 : (List.range' 198 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r8 : (List.range' 264 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r10 : (List.range' 330 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r12 : (List.range' 396 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r14 : (List.range' 462 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r16 : (List.range' 528 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel

end MoserWorm.UpperBound.Fast.Generated
