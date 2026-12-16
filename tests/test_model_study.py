import unittest
import json
from dataclasses import replace

from scripts.model_study import ROOT, perturb, generate, load_config, build


class MessageTests(unittest.TestCase):
    def test_perturbation_holds_demand_fixed(self):
        cfg = load_config(json.loads((ROOT / "fixtures/small.json").read_bytes()))
        world = generate(cfg, 17)
        changed = perturb(world, -30)
        self.assertEqual(replace(changed, messages=world.messages), world)
        for old, new in zip(world.messages, changed.messages, strict=True):
            self.assertEqual(replace(new, eta_ready=old.eta_ready), old)
            self.assertEqual(new.eta_ready, old.eta_ready - 30)
        self.assertFalse(perturb(world, None).messages)

    def test_nominal_and_blackout_controls(self):
        pilot = json.loads((ROOT / "evidence/pilot.json").read_bytes())
        data = build()
        self.assertEqual(len(pilot["worlds"]), len(data["rows"]))
        for world, row in zip(pilot["worlds"], data["rows"], strict=True):
            self.assertEqual(row["seed"], world["seed"])
            for condition, name in (("0", "transfer-aware"), ("blackout", "timetable")):
                self.assertEqual(row[condition]["delay"], world["policies"][name]["total_passenger_seconds"])
                self.assertEqual(row[condition]["open"], world["policies"][name]["unresolved_count"])
        self.assertEqual(data, json.loads((ROOT / "evidence/model-study.json").read_bytes()))
