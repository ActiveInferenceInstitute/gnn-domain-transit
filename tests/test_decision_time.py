"""Check the actual policy arguments, their digests and the resulting decisions."""

import unittest
from copy import deepcopy
from hashlib import sha256

from examples.trace import trace
from studies.decision_time import compare, run
from studies.primary import online as first
from studies.primary import operators as primary
from studies.primary import validation as primary_check
from studies.second import online as other
from studies.second import operators as second
from studies.second import validation as second_check
from vendor.gnn_execute.study import encode


class DecisionTimeTests(unittest.TestCase):
    def observed(self, key, world, p, arm):
        online = first if key == "primary" else other
        calls = []

        def make_policy():
            def inspect(view, settings, name):
                self.assertEqual(settings, {k: p[k] for k in online.POLICY_PARAMETERS})
                self.assertNotIn("seed", settings)
                self.assertEqual(name, arm)
                action = online.decide(view, settings, name)
                calls.append(
                    dict(
                        observation=deepcopy(view),
                        inputs=sha256(encode(view)).hexdigest(),
                        action=deepcopy(action),
                    )
                )
                # Mutating the policy's arguments cannot alter a receipt or the next call.
                view.clear()
                settings.clear()
                return action

            return inspect

        result = run(key, world, p | {"seed": 10001}, arm, policy_factory=make_policy)
        self.assertEqual(calls, result["steps"])
        return result

    def test_compatibility_with_both_generators_and_independent_scores(self):
        for key, op, check in (
            ("primary", primary, primary_check),
            ("second", second, second_check),
        ):
            for phase, patch in op.SPEC["settings"].items():
                p = op.SPEC["parameters"] | patch
                for generate in (op.generate, check.generate):
                    world = generate(10001, p)
                    for arm in (op.SPEC["baseline"], op.SPEC["proposal"]):
                        with self.subTest(key=key, phase=phase, generator=generate, arm=arm):
                            actual = self.observed(key, world, p, arm)["decision"]
                            expected = op.decide(op.observe(world, p), p, arm)
                            self.assertEqual(actual, expected)
                            score = check.score(world, actual, p)
                            for name, value in op.score(world, expected, p).items():
                                self.assertAlmostEqual(score[name], value, delta=1e-9)

    def test_development_pairs_score_both_rules_on_each_world(self):
        for key, op, check in (
            ("primary", primary, primary_check),
            ("second", second, second_check),
        ):
            seeds = [10002, 10001]
            baseline, proposal = op.SPEC["baseline"], op.SPEC["proposal"]
            p = op.SPEC["parameters"] | op.SPEC["settings"]["development"]
            report = compare(key, seeds)
            self.assertEqual(report["schema"], "gnn-decision-time-pairs/2026-12-29")
            self.assertEqual(report["phase"], "development")
            self.assertFalse(report["registered"])
            self.assertEqual(report["custom_arms"], [])
            self.assertEqual((report["baseline"], report["proposal"]), (baseline, proposal))
            self.assertEqual(report["direction"], op.SPEC["direction"])
            self.assertEqual(report["unit"], op.SPEC["unit"])
            self.assertEqual([row["seed"] for row in report["rows"]], seeds)
            gains = []
            for row in report["rows"]:
                self.assertNotIn("inputs", row)
                world = op.generate(row["seed"], p)
                for arm in (baseline, proposal):
                    result = row["arms"][arm]
                    actual = self.observed(key, world, p, arm)
                    self.assertEqual(result["steps"], actual["steps"])
                    self.assertEqual(result["decision"], actual["decision"])
                    independent = check.score(world, result["decision"], p)
                    for name in ("score", "recovery"):
                        self.assertAlmostEqual(result[name], independent[name], delta=1e-9)
                a, b = row["arms"][baseline], row["arms"][proposal]
                self.assertEqual(row["changed"], a["decision"] != b["decision"])
                gains.append(a["score"] - b["score"])  # Both studies minimize cost.
                self.assertEqual(row["gain"], gains[-1])
            self.assertEqual(report["mean_gain"], sum(gains) / len(gains))

    def test_comparison_requires_distinct_development_seeds(self):
        for seeds in ([], [10001, 10001], [60000], [9999], [10064], [10001.0]):
            with self.subTest(seeds=seeds), self.assertRaises(ValueError):
                compare("primary", seeds)

    def test_comparison_creates_new_policies_for_each_arm_and_seed(self):
        histories = []

        class Policy:
            def __init__(self):
                self.calls = []
                histories.append(self.calls)

            def __call__(self, view, settings, arm):
                self.calls.append((arm, deepcopy(view)))
                return 0

        report = compare("second", [10000, 10063], baseline_factory=Policy, proposal_factory=Policy)
        self.assertEqual(report["custom_arms"], [report["baseline"], report["proposal"]])
        expected = []
        for row in report["rows"]:
            for arm, result in row["arms"].items():
                expected.append([(arm, s["observation"]) for s in result["steps"]])
                self.assertGreater(len(result["steps"]), 1)
                self.assertTrue(all(s["action"] == 0 for s in result["steps"]))
            self.assertFalse(row["changed"])
            self.assertEqual(row["gain"], 0)
        self.assertEqual(histories, expected)
        shared = Policy()
        for factory in (lambda: shared, lambda: shared.__call__):
            with self.assertRaisesRegex(ValueError, "fresh callable"):
                compare("second", [10001], baseline_factory=factory, proposal_factory=factory)
            with self.assertRaisesRegex(ValueError, "fresh callable"):
                compare("second", [10001, 10002], proposal_factory=factory)

    def test_public_trace_uses_per_decision_inputs(self):
        for key, op in (("primary", primary), ("second", second)):
            row = trace(key)
            self.assertEqual(row["schema"], "gnn-decision-time/2026-12-29")
            self.assertEqual(
                (row["sample"], row["phase"], row["seed"]), ("historical", "stress", 60000)
            )
            self.assertFalse(row["registered"])
            self.assertEqual(row["custom_arms"], [])
            self.assertNotIn("inputs", row)
            p = op.SPEC["parameters"] | op.SPEC["settings"][row["phase"]]
            world = op.generate(row["seed"], p)
            for arm in (op.SPEC["baseline"], op.SPEC["proposal"]):
                result = self.observed(key, world, p, arm)
                self.assertTrue(result["steps"])
                self.assertEqual(row["arms"][arm], result | op.score(world, result["decision"], p))

    def test_only_settlement_uses_the_successor_gap(self):
        p = primary.SPEC["parameters"] | dict(cycles=2)
        event = dict(ready=40, transfer=13, through=5, message=False, gap=120)
        world = dict(events=[event, dict(event, transfer=1, ready=10)])
        later = deepcopy(world)
        later["events"][0]["gap"] = 470
        for arm in ("nominal_gap", "forecast_gap"):
            result = self.observed("primary", world, p, arm)
            self.assertEqual(result, self.observed("primary", later, p, arm))
            first_step, next_step = result["steps"]
            self.assertEqual(
                first_step["observation"],
                dict(
                    cycle=0, queue=0, opening=dict(ready=40, transfer=13, through=5, message=False)
                ),
            )
            self.assertEqual(next_step["observation"]["queue"], 5)
            self.assertNotEqual(
                primary.score(world, result["decision"], p),
                primary.score(later, result["decision"], p),
            )

    def test_a_later_message_cannot_change_the_first_hold(self):
        p = primary.SPEC["parameters"] | dict(cycles=2)
        event = dict(ready=10, transfer=1, through=5, message=False, gap=120)
        world = dict(events=[event, event])
        changed = dict(events=[event, dict(event, message=True)])
        before = self.observed("primary", world, p, "forecast_gap")["steps"]
        after = self.observed("primary", changed, p, "forecast_gap")["steps"]
        self.assertEqual(before[0], after[0])
        self.assertNotEqual(before[1]["inputs"], after[1]["inputs"])
        self.assertEqual([before[1]["action"], after[1]["action"]], [0, 35])

    def test_platform_releases_are_chronological_even_when_stops_overlap(self):
        p = second.SPEC["parameters"] | dict(
            stops=2, buses=3, headway=10, segment=16, dwell_base=0, dwell_per_rider=0
        )
        world = dict(segment_times=[[14, 13, 14], [12, 13, 14]])
        for arm in ("timetable_hold", "headway_hold"):
            steps = self.observed("second", world, p, arm)["steps"]
            views = [step["observation"] for step in steps]
            self.assertEqual([v["ready"] for v in views], [14, 23, 28, 34, 39, 50])
            self.assertEqual(
                [(v["stop"], v["bus"]) for v in views],
                [(0, 0), (0, 1), (1, 0), (0, 2), (1, 1), (1, 2)],
            )
            for view in views:
                self.assertEqual(set(view), {"stop", "bus", "arrival", "previous", "ready"})
            # The next stop of bus 0 and a following bus at the same stop are both hidden.
            for stop, bus, index in ((1, 0, 2), (0, 2, 3)):
                changed = deepcopy(world)
                changed["segment_times"][stop][bus] += 1
                later = self.observed("second", changed, p, arm)["steps"]
                self.assertEqual(steps[:index], later[:index])
                self.assertNotEqual(steps[index]["inputs"], later[index]["inputs"])
                self.assertNotEqual(steps[index]["action"], later[index]["action"])

    def test_custom_hold_changes_the_next_opening_queue(self):
        p = primary.SPEC["parameters"] | dict(cycles=2)
        event = dict(ready=10, transfer=13, through=0, message=True, gap=120)
        world = dict(events=[event, event])
        for hold, queue in ((0, 5), (35, 0)):
            result = run(
                "primary", world, p, "nominal_gap", policy_factory=lambda h=hold: lambda *_: h
            )
            self.assertEqual(result["steps"][1]["observation"]["queue"], queue)
            self.assertEqual(result["decision"]["holds"], [hold, hold])
