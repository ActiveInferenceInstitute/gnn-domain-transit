import FepSketches.finite_probability
import Mathlib.Tactic.Ring

namespace ValidationTransit

theorem rider_conservation (q arrivals seats : ℕ) :
    min (q + arrivals) seats + (q + arrivals - seats) = q + arrivals := by
  omega

#print axioms rider_conservation

theorem waiting_area (q arrivals interval : ℝ) :
    (q + arrivals) * interval = q * interval + arrivals * interval := by
  ring

#print axioms waiting_area

end ValidationTransit
