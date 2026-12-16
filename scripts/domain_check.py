"""Compare the hold rule with exact passenger time in matched interchange microcases."""

import json
import sys
from dataclasses import replace
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gnn_transit.events import Message, Passenger, Vehicle, World, load_config
from gnn_transit.transfers import run

ARRIVAL = 1500
CADENCES = (550, 600, 650)
READY_OFFSETS = (29, 30, 31, 59, 60, 61)
GROUPS = (0, 1, 2, 4)


def perfect_forecast_config():
    settings = json.loads((ROOT / "fixtures/small.json").read_bytes())
    # Zero error is a controlled limit of the decision formula, outside the active fixture schema.
    return replace(load_config(settings), eta_error_seconds=0)


def stress_cell(config, incumbents, transfers, ready_offset, cadence):
    receiver = Vehicle("A0", "A", 0, ARRIVAL, ARRIVAL, 420)
    next_arrival = ARRIVAL + cadence
    successor = Vehicle("A1", "A", 1, next_arrival, next_arrival, 420)
    ready = ARRIVAL + ready_offset
    feeder_arrival = ready - config.walk_seconds
    feeder = Vehicle("B0", "B", 0, feeder_arrival, feeder_arrival, 360)
    through = tuple(Passenger(f"I{i:02}", "through", ARRIVAL, "A0", None, None)
                    for i in range(incumbents))
    group = tuple(Passenger(f"T{i:02}", "transfer", ready, "B0", "A", "A0")
                  for i in range(transfers))
    message = Message("B0", "B", ARRIVAL - 45, ARRIVAL, ready, transfers)
    world = World((receiver, successor, feeder), through + group, (message,), 0, 0)

    aware, aware_score = run(config, world, "transfer-aware")
    decision = next(event for event in aware["events"]
                    if event["kind"] == "decide" and event["pre_action"]["vehicle"] == "A0")
    selected = decision["hold_seconds"]
    estimated = decision["estimated_net_savings_seconds"]
    scores = {}
    for hold in config.holds_seconds:
        timetable_receiver = replace(receiver, scheduled=ARRIVAL + hold)
        fixed = replace(world, vehicles=(timetable_receiver, successor, feeder))
        _, scored = run(config, fixed, "timetable")
        scores[hold] = scored["score"]["total_passenger_seconds"]
    if aware_score["score"]["total_passenger_seconds"] != scores[selected]:
        raise ValueError("The selected policy changes more than the focal departure")
    room = min(transfers, config.capacity - incumbents)
    exact = {hold: scores[0] - value for hold, value in scores.items()}
    for hold, observed in exact.items():
        captured = room if ready_offset <= hold else 0
        predicted = captured * (cadence - hold) - incumbents * hold
        if observed != predicted:
            raise ValueError(f"Ledger differs from boarding identity at hold {hold}")
    best = min(exact, key=lambda hold: (-exact[hold], hold))
    return {
        "incumbents": incumbents, "transfer_group": transfers, "ready_offset_seconds": ready_offset,
        "next_departure_seconds": cadence, "selected_hold_seconds": selected,
        "best_hold_seconds": best, "estimated_saving_passenger_seconds": estimated,
        "exact_saving_passenger_seconds": exact[selected],
        "regret_passenger_seconds": exact[best] - exact[selected],
        "exact_by_hold": {str(hold): value for hold, value in exact.items()},
    }


def build():
    config = perfect_forecast_config()
    summary = {}
    for cadence in CADENCES:
        rows = [
            stress_cell(config, incumbents, transfers, ready, cadence)
            for incumbents, transfers, ready in product(range(config.capacity + 1), GROUPS, READY_OFFSETS)
        ]
        summary[str(cadence)] = {
            "cells": len(rows),
            "selected_nonzero": sum(row["selected_hold_seconds"] > 0 for row in rows),
            "selected_cost_increase": sum(row["exact_saving_passenger_seconds"] < 0 for row in rows),
            "selected_no_saving": sum(row["selected_hold_seconds"] > 0
                                      and row["exact_saving_passenger_seconds"] == 0 for row in rows),
            "suboptimal_cost": sum(row["regret_passenger_seconds"] > 0 for row in rows),
            "max_regret_passenger_seconds": max(row["regret_passenger_seconds"] for row in rows),
        }
    witnesses = [stress_cell(config, 19, 1, ready, cadence)
                 for ready, cadence in ((30, 550), (30, 600), (30, 650), (31, 600), (61, 600))]
    return {
        "question": "When does a hold chosen with a perfect readiness forecast increase realized passenger time?",
        "finding": (
            f"At realized cadences 550, 600 and 650 seconds, selected holds added delay in "
            f"{summary['550']['selected_cost_increase']}, {summary['600']['selected_cost_increase']} "
            f"and {summary['650']['selected_cost_increase']} cells, respectively. At fixed cadence 600, "
            "a 30-second hold with 19 incumbents and one caught transfer yields zero net saving."
        ),
        "limitation": "This exact, finite stress grid has one connection, perfect readiness and count, no local queue or downstream effects, and known realized successor times only in the comparator.",
        "measures": {"capacity": config.capacity, "nominal_headway_seconds": config.headway_seconds,
                     "through_loads": [0, config.capacity], "group_sizes": list(GROUPS),
                     "ready_offsets_seconds": list(READY_OFFSETS), "summaries": summary, "witnesses": witnesses},
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/domain-check.json").write_bytes(recompute())
