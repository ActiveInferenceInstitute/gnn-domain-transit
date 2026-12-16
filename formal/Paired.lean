import FepSketches.finite_probability
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace TransitPaired

/-- Holding's passenger-time gain increases with the successor gap whenever it captures riders. -/
theorem longer_successor_gain
    (caught incumbent hold early late : ℚ)
    (hcount : 0 ≤ caught) (hgap : early ≤ late) :
    caught * (early - hold) - incumbent * hold ≤
      caught * (late - hold) - incumbent * hold := by
  nlinarith [mul_nonneg hcount (sub_nonneg.mpr hgap)]

/-- Moving the internal departure to the midpoint minimizes the two adjacent waiting triangles. -/
theorem midpoint_wait_decomposition
    (span gap : ℚ) :
    gap ^ 2 / 2 + (span - gap) ^ 2 / 2 =
      span ^ 2 / 4 + (gap - span / 2) ^ 2 := by
  ring

#print axioms longer_successor_gain
#print axioms midpoint_wait_decomposition

end TransitPaired
