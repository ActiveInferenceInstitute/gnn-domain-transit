"""Passenger conservation, causal visibility and replay tests."""

# ruff: noqa: E402

from dataclasses import asdict, replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from independent_scorer import replay_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiment import encode, verify_binding
from gnn_transit.dispatch import POLICIES, View, decide
from gnn_transit.events import Message, Passenger, Vehicle, World, generate, load_config
from gnn_transit.transfers import board, run


class DomainTests(unittest.TestCase):
    def setUp(self) -> None:
        self.record = json.loads((ROOT / "fixtures/small.json").read_bytes())
        self.config = load_config(self.record)
        self.world = generate(self.config, 17)

    def test_discrete_eta_at_boarding_boundary(self) -> None:
        config = replace(self.config, eta_error_seconds=1)
        message = Message("B-1", "B", 1440, 1485, 1551, 1)
        view = View(1490, "A", "A-1", 1500, 1, 0, None, True, message)
        # A 60-second hold catches the earliest of 1550, 1551 and 1552.
        # Gain is 600 / 3 less the incremental 30 seconds for the incumbent.
        self.assertEqual(decide(config, view, "transfer-aware"), (60, 170.0))

    def test_hand_accounting_simultaneous_and_one_second_late(self) -> None:
        a1 = Vehicle("A-1", "A", 0, 100, 100, 90)
        a2 = Vehicle("A-2", "A", 1, 101, 101, 90)
        b1 = Vehicle("B-1", "B", 0, 100, 100, 90)
        people = (
            Passenger("same-time", "transfer", 100, a1.id, "B", b1.id),
            Passenger("late", "transfer", 101, a2.id, "B", b1.id),
            Passenger("alight", "alight", 100, a1.id, None, None),
            Passenger("aboard", "through", 100, b1.id, "B", None),
            Passenger("local", "local", 95, None, "B", None),
        )
        public, private = run(self.config, World((a1, a2, b1), people, (), 1, 2), "timetable")
        score = replay_score(self.record, json.loads(encode(public)), json.loads(encode(private)))
        self.assertEqual(score["missed_transfers"], 1)
        self.assertEqual(score["unresolved_count"], 1)
        self.assertEqual(score["completed_count"], 4)
        self.assertEqual(score["passenger_count"], 5)
        self.assertEqual(score["total_passenger_seconds"], 3504)
        self.assertEqual(score["penalized_passenger_seconds"], 4104)
        self.assertEqual(public["costs"], {"queue_passenger_seconds": 3504,
                                          "onboard_hold_passenger_seconds": 0,
                                          "total_passenger_seconds": 3504})
        self.assertEqual(score["passengers"]["same-time"]["vehicle"], b1.id)
        self.assertEqual(score["passengers"]["late"]["wait_seconds"], 3499)
        self.assertIsNone(score["passengers"]["late"]["vehicle"])

    def test_fifo_and_capacity(self) -> None:
        queue = [Passenger(f"r{i:02}", "local", 30 if i < 22 else 31, None, "B", None) for i in range(23)]
        self.assertEqual(board(list(reversed(queue)), 30, 20), tuple(queue[:20]))
        self.assertEqual(board(queue, 29, 20), ())
        with self.assertRaisesRegex(ValueError, "Negative"):
            board(queue, 30, -1)
        for policy in POLICIES:
            public, private = run(self.config, self.world, policy)
            self.assertTrue(all(event["load"] <= 20 for event in public["events"] if event["kind"] == "depart"))
            self.assertTrue(all(row["wait_seconds"] >= 0 for row in private["score"]["passengers"].values()))

    def test_no_transfer_world(self) -> None:
        config = replace(self.config, routes=tuple(replace(row, transfer_probability=0.) for row in self.config.routes))
        world = replace(generate(config, 17), messages=())
        _, outcome = run(config, world, "transfer-aware")
        _, timetable = run(config, world, "timetable")
        self.assertEqual(outcome["score"], timetable["score"])
        self.assertEqual(outcome["score"]["missed_transfers"], 0)
        self.assertGreater(outcome["score"]["unresolved_count"], 0)

    def view(self) -> View:
        return View(200, "B", "B-1", 200, 3, 0, None, True, Message("A-1", "A", 140, 185, 245, 7))

    def test_stale_missing_and_zero_demand(self) -> None:
        view = self.view()
        stale = replace(view, message=replace(view.message, generated=29, released=74))
        self.assertEqual(decide(self.config, stale, "transfer-aware"), (0, 0.))
        self.assertEqual(decide(self.config, replace(view, message=None), "transfer-aware"), (0, 0.))
        empty = replace(view, message=replace(view.message, estimate_count=0))
        self.assertEqual(decide(self.config, empty, "transfer-aware"), (0, 0.))

    def test_allowed_estimate_changes_action(self) -> None:
        view = self.view()
        self.assertEqual(decide(self.config, view, "transfer-aware")[0], 60)
        too_late = replace(view, message=replace(view.message, eta_ready=400))
        self.assertEqual(decide(self.config, too_late, "transfer-aware")[0], 0)
        full = replace(view, through_load=20)
        self.assertEqual(decide(self.config, full, "transfer-aware")[0], 0)

    def test_public_schema_rejects_hidden_fields_and_unreleased_message(self) -> None:
        view = asdict(self.view())
        with self.assertRaisesRegex(ValueError, "forbidden"):
            View.from_public(view | {"next_arrival_truth": 215}, self.config)
        with self.assertRaisesRegex(ValueError, "forbidden"):
            View.from_public(view | {"message": view["message"] | {"actual_destinations": ["B"]}}, self.config)
        with self.assertRaisesRegex(ValueError, "Invalid connecting message"):
            View.from_public(view | {"message": view["message"] | {"released": 201}}, self.config)

    def test_future_arrival_invariance_before_it_occurs(self) -> None:
        last = max(self.world.vehicles, key=lambda row: row.arrival)
        delayed = replace(last, arrival=last.arrival + 1)
        changed = replace(self.world, vehicles=tuple(delayed if row == last else row for row in self.world.vehicles),
                          passengers=tuple(replace(row, ready=row.ready + 1) if row.from_vehicle == last.id else row
                                           for row in self.world.passengers))
        for policy in POLICIES:
            original, _ = run(self.config, self.world, policy)
            alternate, _ = run(self.config, changed, policy)
            self.assertEqual([row for row in original["events"] if row["time"] < last.arrival],
                             [row for row in alternate["events"] if row["time"] < last.arrival])

    def test_bound_digest(self) -> None:
        source = (ROOT / "models/transfer-holds.gnn.md").read_bytes()
        binding = json.loads((ROOT / "models/transfer-holds.binding.json").read_bytes())
        self.assertEqual(verify_binding(self.config, binding, source), sha256(source).hexdigest())
        with self.assertRaisesRegex(ValueError, "digest"):
            verify_binding(self.config, binding, source + b"\n")
        binding["factors"]["estimate"] = ["events.NoSuchEstimate"]
        with self.assertRaisesRegex(ValueError, "adapter"):
            verify_binding(self.config, binding, source)

    def test_independent_replay_rejects_inconsistent_costs_and_departure(self) -> None:
        public, private = run(self.config, self.world, "transfer-aware")
        private = json.loads(encode(private))
        public["costs"]["queue_passenger_seconds"] -= 1
        with self.assertRaisesRegex(ValueError, "Public costs"):
            replay_score(self.record, public, private)
        public["costs"]["queue_passenger_seconds"] += 1
        next(row for row in public["events"] if row["kind"] == "depart")["load"] += 1
        with self.assertRaisesRegex(ValueError, "Seat assignment"):
            replay_score(self.record, public, private)

    def test_seed_17_cli_is_deterministic_and_independently_scored(self) -> None:
        items = []
        with TemporaryDirectory() as folder:
            for trial in range(2):
                output = Path(folder) / f"run-{trial}.json"
                subprocess.run([sys.executable, "experiment.py", "--config", "fixtures/small.json", "--seed", "17",
                                "--output", str(output)], cwd=ROOT, capture_output=True, check=True)
                raw = output.read_bytes()
                public, private = json.loads(raw), json.loads(output.with_suffix(".evaluator.json").read_bytes())
                self.assertEqual(private["public_sha256"], sha256(raw).hexdigest())
                self.assertEqual(replay_score(self.record, public, private)["total_passenger_seconds"], 30229)
                self.assertFalse({"world", "score", "passengers"} & public.keys())
                del public["execution"]
                items.append((encode(public), encode(private["score"])))
        self.assertEqual(*items)
