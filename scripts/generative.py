"""Paired transit dispatch under uncertain transfers and successor departures."""

import json
from collections import Counter
from dataclasses import replace
from functools import lru_cache, partial
from math import comb, fsum
from pathlib import Path
from statistics import mean

from gnn_research.probability import posterior
from gnn_research.runtime import rng
from src.gnn_transit.dispatch import at_least
from src.gnn_transit.events import generate, load_config
from src.gnn_transit.transfers import run

SPEC = {
    "question": "Does forecasting the successor departure change the passenger-time value of a hold?",
    "finding": "Matched dispatch replays compare nominal-headway advice with seat- and successor-aware holds.",
    "limitation": "Synthetic interchange with fixed successor schedules, independent arrival jitter and no downstream response.",
    "unit": "accrued passenger-seconds per world",
    "baseline": "nominal_hold",
    "proposal": "forecast_hold",
    "direction": "min",
    "development": "regular_service",
    "heldout": "shorter_successor",
    "roles": {
        "arrival": "HiddenState", "readiness": "HiddenState", "forecast": "Observation",
        "hold": "Action", "clock": "Time",
    },
    "parameters": {
        "nominal_headway": 600, "short_headway": 525, "development_jitter": 55,
        "heldout_jitter": 80, "capacity": 20, "hold_short": 30, "hold_long": 60,
        "recovery_offset": 300, "recovery_capacity": 5, "recovery_headway": 600,
    },
}
P = SPEC["parameters"]
FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "small.json"
CONDITIONS = {
    "regular_service": (P["nominal_headway"], P["development_jitter"]),
    "shorter_successor": (P["short_headway"], P["heldout_jitter"]),
}


@lru_cache(maxsize=128)
def count_law(probability, observed, capacity):
    """Posterior transfer count under the fixture's load and clipped report law."""
    prior = tuple(
        fsum(comb(load, n) * probability ** n * (1 - probability) ** (load - n)
             for load in range(max(n, capacity // 2), capacity + 1))
        / (capacity - capacity // 2 + 1)
        for n in range(capacity + 1)
    )
    likelihood = tuple(
        sum(max(0, min(capacity, n + error)) == observed for error in range(-2, 3)) / 5
        for n in range(capacity + 1)
    )
    return posterior(prior, likelihood)


def ready_support(prior_ready, jitter, reported_ready, error, first_unarrived_ready):
    low = max(prior_ready - jitter, reported_ready - error, first_unarrived_ready)
    high = min(prior_ready + jitter, reported_ready + error)
    return range(low, high + 1)


def capture_gain(caught, incumbents, successor, hold):
    return caught * (successor - hold) - incumbents * hold


def marginal_gain(readiness, expected_group, incumbents, successor, baseline, hold):
    # Ready offsets and departures all use seconds relative to the same decision.
    if not readiness:
        return 0.0
    newly_caught = sum(baseline < ready <= hold for ready in readiness) / len(readiness)
    already_caught = sum(ready <= baseline for ready in readiness) / len(readiness)
    return capture_gain(
        expected_group * newly_caught, incumbents + expected_group * already_caught,
        successor - baseline, hold - baseline,
    )


@lru_cache(maxsize=256)
def expected_departure(planned, jitter, holds):
    return mean(
        actual + next((hold for hold in holds if hold >= planned - actual), holds[-1])
        for actual in range(planned - jitter, planned + jitter + 1)
    )


def choose_forecast(config, view, _policy, *, schedule_headway, use_nominal_successor=False):
    """Use only the current public view, known generator law and published schedule."""
    timetable = at_least(config, view.scheduled - view.time)
    message = view.message
    if message is None or view.time - message.generated > config.message_max_age_seconds:
        return timetable, 0.0
    room_after_through = config.capacity - view.through_load
    already_waiting = min(view.queue, room_after_through)
    room = room_after_through - already_waiting
    if room <= 0:
        return timetable, 0.0
    route = next(route for route in config.routes if route.id == message.route)
    law = count_law(route.transfer_probability, message.estimate_count, config.capacity)
    expected_group = fsum(min(count, room) * mass for count, mass in enumerate(law))
    # Reports remain available only while the feeder has not arrived.
    ready_absolute = ready_support(
        message.generated + config.message_lead_seconds + config.walk_seconds,
        config.arrival_jitter_seconds, message.eta_ready, config.eta_error_seconds,
        view.time + 1 + config.walk_seconds,
    )
    readiness = range(ready_absolute.start - view.time, ready_absolute.stop - view.time)
    if not view.has_successor:
        successor = config.horizon_seconds - view.time
    elif use_nominal_successor:
        successor = config.headway_seconds
    else:
        successor = expected_departure(
            view.scheduled + schedule_headway, config.arrival_jitter_seconds, config.holds_seconds,
        ) - view.time
    options = {
        hold: marginal_gain(
            readiness, expected_group, view.through_load + already_waiting, successor, timetable, hold,
        )
        for hold in config.holds_seconds if hold > timetable
    }
    best_hold = max(options, key=options.__getitem__) if options else timetable
    if best_hold == timetable or options[best_hold] <= 0:
        return timetable, 0.0
    return best_hold, options[best_hold]


def recovery_wait(counts, offset, seats, headway):
    return sum(
        offset + rank // seats * headway for count in counts for rank in range(count)
    )


def world(seed, scenario):
    if scenario not in CONDITIONS:
        raise ValueError(f"Unknown transit scenario {scenario!r}")
    headway, jitter = CONDITIONS[scenario]
    config = load_config(json.loads(FIXTURE.read_bytes()))
    config = replace(config, arrival_jitter_seconds=jitter)
    shared_seed = rng(seed, "interchange", scenario).getrandbits(63)
    latent = generate(replace(config, headway_seconds=headway), shared_seed)
    candidate = partial(choose_forecast, schedule_headway=headway)
    nominal_successor = partial(candidate, use_nominal_successor=True)
    arms = {
        "headway": run(config, latent, "headway"),
        "nominal_hold": run(config, latent, "transfer-aware"),
        "forecast_hold": run(config, latent, "transfer-aware", decision_rule=candidate),
        "nominal_successor": run(config, latent, "transfer-aware", decision_rule=nominal_successor),
    }
    scores, recovery, public, truth = {}, {}, {}, {}
    for arm, (observed, evaluated) in arms.items():
        score = evaluated["score"]
        scores[arm] = score["total_passenger_seconds"]
        if observed["costs"]["total_passenger_seconds"] != scores[arm]:
            raise ValueError("Accrued passenger time disagrees between event and rider ledgers")
        queues = Counter(
            person.route for person in latent.passengers if score["passengers"][person.id]["unresolved"]
        )
        if any(observed["terminal"]["waiting"].get(route, 0) != count for route, count in queues.items()):
            raise ValueError("Evaluator queues disagree with terminal trace")
        extra = recovery_wait(queues.values(), P["recovery_offset"], P["recovery_capacity"], P["recovery_headway"])
        recovery[arm] = scores[arm] + extra
        public[arm] = {
            "decisions": [event for event in observed["events"] if event["kind"] == "decide"],
            "departures": observed["terminal"]["departures"], "terminal_queues": observed["terminal"]["waiting"],
        }
        truth[arm] = {
            "rider_wait_seconds": [record["wait_seconds"] for record in score["passengers"].values()],
            "unresolved": score["unresolved_count"], "missed_transfers": score["missed_transfers"],
            "p95_wait_seconds": score["wait95_seconds"], "recovery_extra_seconds": extra,
        }
    return {
        "scores": scores, "recovery": recovery,
        "public": {"schedule_headway_seconds": headway, "arms": public},
        "truth": {"arrival_seconds": {v.id: v.arrival for v in latent.vehicles}, "outcomes": truth},
    }


def microcase():
    return {
        "gain_ready_at_door": marginal_gain(range(30, 31), 1, 19, 550, 0, 30),
        "gain_ready_after_door": marginal_gain(range(31, 32), 1, 19, 550, 0, 30),
        "recovery_extra_seconds": recovery_wait((7, 1), 300, 5, 600),
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=SPEC["question"])
    parser.add_argument("--seed", type=int, default=1000)
    parser.add_argument("--scenario", choices=(SPEC["development"], SPEC["heldout"]),
                        default=SPEC["development"])
    args = parser.parse_args()
    print(json.dumps(world(args.seed, args.scenario), indent=2, allow_nan=False))
