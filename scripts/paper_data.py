"""Regenerate the ten paired development worlds used in the manuscript."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from experiment import digest, encode, read_json, verify_binding
from gnn_transit.dispatch import POLICIES
from gnn_transit.events import World, generate, load_config
from gnn_transit.transfers import run
from independent_scorer import replay_score


def first_bus_comparison(world: World, traces: dict, scores: dict) -> dict:
    base, held = "timetable", "transfer-aware"
    vehicle = world.vehicles[0].id
    decisions = {policy: next(event for event in traces[policy]["events"]
                              if event["kind"] == "decide" and event["pre_action"]["vehicle"] == vehicle)
                 for policy in (base, held)}
    groups = {}
    for person in world.passengers:
        original = scores[base]["passengers"][person.id]
        changed = scores[held]["passengers"][person.id]
        if original["wait_seconds"] == changed["wait_seconds"]:
            continue
        details = groups.setdefault(person.kind, [])
        details.append({"ready_at": person.ready, "timetable_wait": original["wait_seconds"],
                        "transfer_aware_wait": changed["wait_seconds"],
                        "timetable_vehicle": original["vehicle"], "transfer_aware_vehicle": changed["vehicle"]})

    return {
        "vehicle": vehicle,
        "decisions": decisions,
        "departures": {policy: traces[policy]["terminal"]["departures"] for policy in (base, held)},
        "affected_riders": groups,
        "riders_by_kind": {kind: len(rows) for kind, rows in groups.items()},
        "savings_passenger_seconds": scores[base]["total_passenger_seconds"] - scores[held]["total_passenger_seconds"],
    }


def main() -> None:
    path = ROOT / "fixtures/small.json"
    raw = path.read_bytes()
    record = read_json(raw)
    config = load_config(record)
    source = verify_binding(config, read_json((ROOT / "models/transfer-holds.binding.json").read_bytes()),
                            (ROOT / "models/transfer-holds.gnn.md").read_bytes())
    seeds = list(range(10))
    worlds = []
    changes = {base: [] for base in POLICIES[:-1]}
    for seed in (*seeds, 17):
        world = generate(config, seed)
        scores = {}
        results = {}
        traces = {}
        for policy in POLICIES:
            public, evaluator = run(config, world, policy)
            score = replay_score(record, public, evaluator)
            scores[policy] = score
            traces[policy] = public
            results[policy] = {key: value for key, value in score.items() if key != "passengers"}
            results[policy]["holds"] = sum(event["hold_seconds"] > 0 for event in public["events"]
                                           if event["kind"] == "decide")
        row = {"seed": seed, "passenger_seed": world.passenger_seed, "travel_seed": world.travel_seed,
               "policies": results}
        if seed == 17:
            replay = row | {"first_bus_comparison": first_bus_comparison(world, traces, scores)}
            continue
        worlds.append(row)
        transit = scores["transfer-aware"]
        for baseline in changes:
            base = scores[baseline]
            deltas = [person["wait_seconds"] - base["passengers"][pid]["wait_seconds"]
                      for pid, person in transit["passengers"].items()]
            changes[baseline].append({"seed": seed, "delta_passenger_seconds": sum(deltas),
                                      "riders_with_less_wait": sum(delta < 0 for delta in deltas),
                                      "riders_with_more_wait": sum(delta > 0 for delta in deltas)})

    means = {policy: {key: sum(row["policies"][policy][key] for row in worlds) / len(worlds)
                      for key in worlds[0]["policies"][policy]} for policy in POLICIES}

    def panel(title: str, unit: str, statistic: str, caption: str, scale: int = 1) -> dict:
        return {"title": title, "unit": unit, "labels": ["Timetable", "Headway", "Transfer-aware"],
                "values": [round(means[policy][statistic] / scale, 2) for policy in POLICIES], "caption": caption}

    data = {
        "title": "Bus Holding with Delayed Transfer Estimates",
        "short": "Bus Holding and Transfers",
        "question": "When should a bus wait for a connection if the connecting bus estimate arrives late?",
        "findings": (
            f"Across ten matched synthetic worlds, transfer-aware dispatch recorded "
            f"{means['transfer-aware']['total_passenger_seconds'] / 60:.1f} passenger-minutes of delay per world, "
            f"compared with {means['timetable']['total_passenger_seconds'] / 60:.1f} for timetable dispatch."
        ),
        "limits": "The ten development worlds use a single synthetic interchange with idealized forecast errors and no downstream effects.",
        "panels": [
            panel("Passenger delay", "passenger-minutes", "total_passenger_seconds",
                  "This mean counts queueing until boarding or closing and hold time borne by riders already aboard.", 60),
            panel("Missed planned connections", "riders", "missed_transfers",
                  "This is the average number of riders per world who missed a scheduled connection they could have made under the published timetable."),
            panel("95th-percentile passenger delay", "seconds", "wait95_seconds",
                  "Each value averages the within-world 95th percentile and includes censored waits through closing."),
            panel("Unresolved journeys at closing", "riders", "unresolved_count",
                  "This mean counts riders left at the interchange when all service has ended."),
        ],
        "config_sha256": digest(raw), "source_sha256": source, "seeds": seeds,
        "means_per_world": means, "worlds": worlds, "paired_transfer_aware_minus_baseline": changes,
        "separate_replay": replay,
    }
    (ROOT / "evidence/pilot.json").write_bytes(encode(data))
    print(f"{len(worlds)} matched worlds, {len(POLICIES)} policies. {data['findings']}")


if __name__ == "__main__":
    main()
