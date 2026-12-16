import FepSketches.finite_probability
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! One connection and a fixed successor departure. Counts include only riders
who change departure times when the focal bus is held. -/
namespace GnnTransitDomain

open FEP
open scoped BigOperators

def gain (caught incumbents successor hold : ℝ) : ℝ :=
  caught * (successor - hold) - incumbents * hold

/-- A hold is strictly beneficial exactly when the headway-scale saving pays for
holding everyone whose departure the action changes. -/
theorem hold_benefit_iff (caught incumbents successor hold : ℝ) :
    0 < gain caught incumbents successor hold ↔
      (caught + incumbents) * hold < caught * successor := by
  unfold gain
  rw [mul_sub, add_mul, sub_pos, lt_sub_iff_add_lt, add_comm (incumbents * hold)]

/-- At nominal cadence, omitting the caught group's hold overstates the gain
by exactly its added waiting time. -/
theorem offset_from_gross_headway (caught incumbents successor hold : ℝ) :
    caught * successor - incumbents * hold - gain caught incumbents successor hold =
      caught * hold := by
  unfold gain
  ring

/-- With a finite point forecast for the caught count, its expected score is
the exact ledger identity conditional on the realized successor time. -/
theorem point_forecast_value (n : ℕ) (caught : Fin n)
    (incumbents successor hold : ℝ) :
    (∑ g : Fin n, FiniteLaw.pointMass caught g * gain g.val incumbents successor hold) =
      gain caught.val incumbents successor hold := by
  simp [FiniteLaw.pointMass]

#print axioms hold_benefit_iff
#print axioms offset_from_gross_headway
#print axioms point_forecast_value

/-- Averaging across two possible caught counts commutes with scoring a
fixed hold and successor. This is the finite two-point version of the
conditional expectation used by the dispatcher. -/
theorem expected_caught_gain (weight caught₁ caught₂ incumbents successor hold : ℝ) :
    weight * gain caught₁ incumbents successor hold +
        (1 - weight) * gain caught₂ incumbents successor hold =
      gain (weight * caught₁ + (1 - weight) * caught₂) incumbents successor hold := by
  unfold gain
  ring

/-- Shortening an otherwise identical successor strictly lowers the value
of a hold whenever the hold catches a positive number of additional riders. -/
theorem shorter_successor_lowers_gain (caught incumbents early late hold : ℝ)
    (hCaught : 0 < caught) (hEarlier : early < late) :
    gain caught incumbents early hold < gain caught incumbents late hold := by
  unfold gain
  have h := mul_lt_mul_of_pos_left (sub_lt_sub_right hEarlier hold) hCaught
  linarith

/-- Error from the nominal gross-headway heuristic separates the timetable
mismatch from the extra wait during the focal hold. -/
theorem nominal_gross_bias (caught incumbents nominal actual hold : ℝ) :
    caught * nominal - incumbents * hold - gain caught incumbents actual hold =
      caught * ((nominal - actual) + hold) := by
  unfold gain
  ring

#print axioms expected_caught_gain
#print axioms shorter_successor_lowers_gain
#print axioms nominal_gross_bias

end GnnTransitDomain
