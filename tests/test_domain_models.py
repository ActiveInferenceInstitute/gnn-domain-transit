import unittest
from copy import deepcopy

from studies.primary import operators as a
from studies.second import operators as b


class TransitStudies(unittest.TestCase):
    def test_transfer_boundary_and_queue_carryover_ledger(self):
        p = a.SPEC["parameters"] | dict(cycles=2, capacity=3, successor_capacity=2,
                                       cycle=100, nominal=50, hold=10)
        one = dict(ready=10, transfer=6, through=2, message=True, gap=40)
        two = dict(ready=11, transfer=1, through=0, message=False, gap=30)
        # 2 through riders wait 10, 1 transfer waits 0, 2 wait 30, and 3 wait 90.
        self.assertEqual(a.step(0, one, 40, 10, p), (3, 350))
        # Three old riders leave at time zero and the new rider waits 30 - 11.
        self.assertEqual(a.score(dict(events=[one, two]), dict(holds=[10, 0]), p),
                         dict(score=369, recovery=0))
        self.assertEqual(a.clearance(3, p), 250)

    def test_successor_forecast_reverses_hold_and_unreleased_gap_does_not(self):
        p = a.SPEC["parameters"]
        event = dict(ready=10, transfer=1, through=5, message=False, gap=120)
        w = dict(events=[event])
        obs = a.observe(w, p)
        self.assertEqual(a.decide(obs, p, "nominal_gap")["holds"], [35])
        self.assertEqual(a.decide(obs, p, "forecast_gap")["holds"], [0])
        future = deepcopy(w)
        future["events"][0]["gap"] = 470
        self.assertEqual(a.decide(a.observe(future, p), p, "forecast_gap")["holds"], [0])
        self.assertEqual(a._choose(7, event, p, "nominal_gap"), 0)

    def test_headway_wait_triangle_and_holding_cost(self):
        p = b.SPEC["parameters"] | dict(stops=1, buses=2, headway=10, segment=20,
                                       demand=1, dwell_base=0, dwell_per_rider=0,
                                       hold_cap=5, through=2)
        w = dict(segment_times=[[24, 17]])
        obs = b.observe(w, p)
        timetable = b.decide(obs, p, "timetable_hold")
        regulated = b.decide(obs, p, "headway_hold")
        self.assertEqual(timetable["holds"], [[0, 3]])
        self.assertEqual(regulated["holds"], [[0, 5]])
        # Timetable departures 24 and 30 and boundaries 10 and 40 give gaps 14, 6 and 10.
        self.assertEqual(b.score(w, timetable, p), dict(score=172.0, recovery=4.0))
        # Regulated departures 24 and 32 give gaps 14, 8 and 8.
        self.assertEqual(b.score(w, regulated, p), dict(score=172.0, recovery=2.0))

    def test_first_bus_policy_uses_no_future_running_time(self):
        p = b.SPEC["parameters"]
        w = b.generate(13, p)
        changed = deepcopy(w)
        changed["segment_times"][0][1] += 1000
        self.assertEqual(b.decide(b.observe(w, p), p, "headway_hold")["holds"][0][0],
                         b.decide(b.observe(changed, p), p, "headway_hold")["holds"][0][0])
