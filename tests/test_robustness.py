import unittest
from fractions import Fraction

from scripts.robustness import build, summarize


class UnresolvedPenaltyTests(unittest.TestCase):
    def test_policy_order_can_reverse_despite_winning_most_worlds(self):
        result = build()
        overall = result["overall"]
        crossing = Fraction(overall["finite_nonnegative_tie_seconds"])
        self.assertEqual(crossing, Fraction(7408, 9))
        self.assertEqual(sum(
            row["accrued_delta"] + crossing * row["unresolved_delta"]
            for row in result["worlds"]
        ), 0)
        at_900 = next(row for row in overall["sweep"] if row["penalty_seconds"] == 900)
        self.assertEqual(at_900["mean_score_delta_passenger_seconds"], 69.2)
        self.assertEqual(at_900["transfer_aware_wins"], 7)

    def test_equal_unresolved_totals_cannot_create_a_finite_break_even(self):
        result = summarize([
            {"accrued_delta": -10, "unresolved_delta": 1},
            {"accrued_delta": 6, "unresolved_delta": -1},
        ])
        self.assertIsNone(result["finite_nonnegative_tie_seconds"])
        self.assertEqual([row["mean_score_delta_passenger_seconds"] for row in result["sweep"]],
                         [-2] * 4)
