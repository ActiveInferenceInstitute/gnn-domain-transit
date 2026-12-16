"""Resolve terminal queues with matched capacity-constrained recovery service."""

import json
import sys
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gnn_transit.events import generate, load_config  # noqa: E402
from gnn_transit.transfers import board, run  # noqa: E402

SEEDS = range(100, 164)
POLICIES = ("headway", "transfer-aware")
COHORTS = ("transfer", "local", "through")
OFFSETS = (0, 300, 600, 1200)
RECOVERY_SEATS = (5, 20)


def recover(queued, horizon, offset, capacity, headway):
    """Assign fixed post-cutoff empty departures to each route's frozen queue."""
    waits = {}
    queues = {
        route: [person for person in queued if person.route == route]
        for route in sorted({person.route for person in queued})
    }
    for queue in queues.values():
        departure = horizon + offset
        while queue:
            boarded = board(queue, departure, capacity)
            if not boarded:
                raise ValueError("Recovery requires positive capacity and a ready terminal queue")
            waits.update({person.id: departure - horizon for person in boarded})
            assigned = {person.id for person in boarded}
            queue = [person for person in queue if person.id not in assigned]
            departure += headway
    return waits


def policy_case(config, world, policy):
    public, hidden = run(config, world, policy)
    metrics = hidden["score"]
    records = metrics["passengers"]
    waits = Counter()
    queued = []
    for person in world.passengers:
        record = records[person.id]
        waits[person.kind] += record["wait_seconds"]
        if record["unresolved"]:
            queued.append(person)
    if sum(waits.values()) != public["costs"]["total_passenger_seconds"]:
        raise ValueError("Passenger sums disagree with the event ledger")
    if len(queued) != sum(public["terminal"]["waiting"].values()):
        raise ValueError("Recovery cohort disagrees with the terminal queue")
    recovered = {}
    for cap in RECOVERY_SEATS:
        for offset in OFFSETS:
            extra = recover(queued, config.horizon_seconds, offset, cap, config.headway_seconds)
            recovered[f"{cap}/{offset}"] = sum(extra.values())
    return {
        "accrued": {cohort: waits[cohort] for cohort in COHORTS},
        "unresolved": {cohort: sum(p.kind == cohort for p in queued) for cohort in COHORTS},
        "missed_connections": metrics["missed_transfers"],
        "recovery_extra_seconds": recovered,
    }


def sample_interval(values):
    rng = Random(2729)
    means = sorted(mean(rng.choices(values, k=len(values))) for _ in range(2000))
    return [means[49], means[1949]]


def study():
    config = load_config(json.loads((ROOT / "fixtures/small.json").read_bytes()))
    rows = []
    for seed in SEEDS:
        world = generate(config, seed)
        arms = {policy: policy_case(config, world, policy) for policy in POLICIES}
        headway, aware = [arms[policy] for policy in POLICIES]
        cohort_delta = {
            group: aware["accrued"][group] - headway["accrued"][group] for group in COHORTS
        }
        accrued = sum(cohort_delta.values())
        rows.append(
            {
                "seed": seed,
                "arms": arms,
                "accrued_delta": accrued,
                "cohort_delta": cohort_delta,
                "unresolved_delta": sum(aware["unresolved"].values())
                - sum(headway["unresolved"].values()),
                "recovered_delta": {
                    arm: accrued
                    + aware["recovery_extra_seconds"][arm]
                    - headway["recovery_extra_seconds"][arm]
                    for arm in aware["recovery_extra_seconds"]
                },
            }
        )
    summary = {}
    for cap in RECOVERY_SEATS:
        for offset in OFFSETS:
            key = f"{cap}/{offset}"
            values = [row["recovered_delta"][key] for row in rows]
            summary[key] = {
                "mean_delta": mean(values),
                "bootstrap_95": sample_interval(values),
                "transfer_aware_wins": sum(value < 0 for value in values),
            }
    return {
        "schema": "gnn-transit/terminal-recovery-extension-v1",
        "analysis": "Transfer-aware minus headway in fixed worlds with frozen terminal recovery queues.",
        "seconds_at_cutoff": config.horizon_seconds,
        "seconds_between_recovery_departures": config.headway_seconds,
        "rows": rows,
        "recovery": summary,
        "cohort_mean_deltas": {
            group: mean(row["cohort_delta"][group] for row in rows) for group in COHORTS
        },
        "mean_accrued_delta": mean(row["accrued_delta"] for row in rows),
        "accrued_bootstrap_95": sample_interval([row["accrued_delta"] for row in rows]),
        "mean_unresolved_delta": mean(row["unresolved_delta"] for row in rows),
        "plot": {
            "title": "Passenger delay with five-seat recovery departures",
            "unit": "mean difference in passenger-seconds",
            "labels": [f"+{offset} s" for offset in OFFSETS],
            "values": [summary[f"5/{offset}"]["mean_delta"] for offset in OFFSETS],
            "caption": "Transfer-aware minus headway, including terminal recovery. "
            "Labels show first departure offset. Each route has five seats every 600 seconds.",
        },
    }


def recompute():
    return (json.dumps(study(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/extension.json").write_bytes(recompute())
