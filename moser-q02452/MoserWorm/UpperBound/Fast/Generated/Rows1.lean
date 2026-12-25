import MoserWorm.UpperBound.Fast.Tree
import MoserWorm.UpperBound.Fast.Generated.Labels

set_option maxRecDepth 1000000
set_option linter.all false

noncomputable section
namespace MoserWorm.UpperBound.Fast.Generated
open Certificate

theorem r1 : (List.range' 33 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r3 : (List.range' 99 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r5 : (List.range' 165 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r7 : (List.range' 231 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r9 : (List.range' 297 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r11 : (List.range' 363 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r13 : (List.range' 429 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel
theorem r15 : (List.range' 495 33).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel

end MoserWorm.UpperBound.Fast.Generated
