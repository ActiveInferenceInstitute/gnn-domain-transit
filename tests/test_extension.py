import unittest

from scripts.extension import ROOT, recompute, recover

# isort: split

from gnn_transit.events import Passenger


class ExtensionTests(unittest.TestCase):
    def test_recovery_is_route_specific_and_fifo(self):
        passengers = (
            Passenger("a-new", "local", 35, None, "A", None),
            Passenger("b-first", "transfer", 34, "B-1", "A", None),
            Passenger("a-peer", "local", 34, None, "A", None),
            Passenger("free", "local", 39, None, "B", None),
        )
        waits = recover(passengers, 40, 10, 1, 20)
        self.assertEqual(waits, {"a-peer": 10, "b-first": 30, "a-new": 50, "free": 10})
        later = recover(passengers, 40, 25, 1, 20)
        self.assertEqual(sum(later.values()) - sum(waits.values()), 15 * len(passengers))
        unlimited = recover(passengers, 40, 10, 20, 20)
        self.assertEqual(sum(unlimited.values()), 10 * len(passengers))

    def test_saved_evidence(self):
        self.assertEqual(recompute(), (ROOT / "evidence/extension.json").read_bytes())
