"""Hand calculations and policy-observation boundary checks for transit."""

from dataclasses import replace
from pathlib import Path
import json
import unittest

from scripts.generative import (
    P, SPEC, choose_forecast, count_law, expected_departure, microcase, ready_support, world,
)
from src.gnn_transit.dispatch import View
from src.gnn_transit.events import Message, generate, load_config
from src.gnn_transit.transfers import run


class TransitGenerativeTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config(json.loads(Path("fixtures/small.json").read_text()))

    def test_boundary_ledger(self):
        observed = microcase()
        self.assertEqual(observed["gain_ready_at_door"], (550 - 30) - 19 * 30)
        self.assertEqual(observed["gain_ready_after_door"], -19 * 30)
        self.assertEqual(observed["recovery_extra_seconds"], 8 * 300 + 2 * 600)

    def test_count_with_clipping(self):
        got = count_law(0.5, 0, 2)
        # Equal probability of loads one/two. For a reported zero, 3/5 of
        # errors qualify with count zero, 2/5 with one, and 1/5 with two.
        conditional_weights = (0.375 * 3, 0.5 * 2, 0.125)
        for actual, expected in zip(got, conditional_weights, strict=True):
            self.assertAlmostEqual(actual, expected / sum(conditional_weights))

    def test_ready_and_successor_forecast_boundaries(self):
        self.assertEqual(tuple(ready_support(34, 6, 40, 10, 31)), tuple(range(31, 41)))
        self.assertEqual(tuple(ready_support(20, 2, 50, 2, 1)), ())
        self.assertEqual(expected_departure(100, 1, (0, 30, 60)), (129 + 100 + 101) / 3)

    def test_fallback_and_full_bus(self):
        view = View(1500, "A", "A0", 1530, 2, 0, None, True, None)
        self.assertEqual(choose_forecast(self.config, view, "transfer-aware", schedule_headway=525), (30, 0))
        message = Message("B0", "B", 1450, 1495, 1540, 10)
        view = replace(view, through_load=20, message=message)
        self.assertEqual(choose_forecast(self.config, view, "transfer-aware", schedule_headway=525), (30, 0))

    def test_future_actual_arrival_cannot_influence_first_decision(self):
        original = generate(self.config, 17)
        last = max(original.vehicles, key=lambda vehicle: vehicle.arrival)
        later = replace(original, vehicles=tuple(
            replace(v, arrival=v.arrival + 5) if v.id == last.id else v for v in original.vehicles
        ))

        def policy(config, view, name):
            return choose_forecast(config, view, name, schedule_headway=600)

        traces = [run(self.config, latent, "transfer-aware", decision_rule=policy)[0]["events"]
                  for latent in (original, later)]
        first = [next(event for event in trace if event["kind"] == "decide") for trace in traces]
        self.assertEqual(*first)

    def test_paired_policy_costs_and_actuator(self):
        row = world(50000, SPEC["heldout"])
        for arm, trace in row["public"]["arms"].items():
            self.assertTrue(all(event["hold_seconds"] in (0, 30, 60) for event in trace["decisions"]))
            outcome = row["truth"]["outcomes"][arm]
            self.assertEqual(row["scores"][arm], sum(outcome["rider_wait_seconds"]))
            waits = [
                P["recovery_offset"] + P["recovery_headway"] * (position // P["recovery_capacity"])
                for size in trace["terminal_queues"].values() for position in range(size)
            ]
            self.assertEqual(row["recovery"][arm], row["scores"][arm] + sum(waits))
