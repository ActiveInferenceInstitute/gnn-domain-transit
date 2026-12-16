import unittest

from scripts.domain_check import ROOT, perfect_forecast_config, recompute, stress_cell


class DomainCheckTests(unittest.TestCase):
    def test_closed_door_boundary_and_delay_reversal(self):
        config = perfect_forecast_config()
        at_door = stress_cell(config, 19, 1, 30, 550)
        after_door = stress_cell(config, 19, 1, 31, 550)
        self.assertEqual(at_door["selected_hold_seconds"], 30)
        self.assertEqual(at_door["estimated_saving_passenger_seconds"], 30)
        self.assertEqual(at_door["exact_saving_passenger_seconds"], -50)
        self.assertEqual(after_door["exact_by_hold"]["30"], -570)
        self.assertEqual(after_door["selected_hold_seconds"], 0)

    def test_full_bus_and_longer_successor_cadence(self):
        config = perfect_forecast_config()
        full = stress_cell(config, 20, 4, 30, 600)
        self.assertEqual(full["selected_hold_seconds"], 0)
        self.assertEqual(full["exact_by_hold"]["30"], -600)
        later = stress_cell(config, 19, 1, 30, 650)
        self.assertEqual(later["best_hold_seconds"], 30)
        self.assertEqual(later["exact_saving_passenger_seconds"], 50)

    def test_saved_evidence(self):
        self.assertEqual(recompute(), (ROOT / "evidence/domain-check.json").read_bytes())
