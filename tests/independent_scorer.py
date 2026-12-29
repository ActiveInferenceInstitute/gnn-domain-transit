"""Independently reconstruct seat assignments and passenger costs from paired traces."""

import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path

EVENT_ORDER = {label: index for index, label in enumerate(("arrive", "alight", "join", "decide", "board", "depart"))}


def replay_score(config: dict, public: dict, evaluator: dict) -> dict:
    events = public["events"]
    timing = [(event["time"], EVENT_ORDER[event["kind"]]) for event in events]
    if timing != sorted(timing) or any(not 0 <= time <= config["horizon_seconds"] for time, _ in timing):
        raise ValueError("Events are outside the horizon or out of order")
    cars = {}
    for row in evaluator["world"]["vehicles"]:
        vehicle_id = row.get("id")
        if not isinstance(vehicle_id, str) or not vehicle_id or vehicle_id in cars:
            raise ValueError("Vehicle IDs must be unique nonempty strings")
        arrival = row.get("arrival")
        if type(arrival) is not int or not 0 <= arrival <= config["horizon_seconds"]:
            raise ValueError("Invalid vehicle arrival second")
        cars[vehicle_id] = row
    passengers = evaluator["world"]["passengers"]
    for passenger in passengers:
        if passenger["kind"] != "transfer":
            continue
        feeder_id = passenger.get("from_vehicle")
        feeder = cars.get(feeder_id) if isinstance(feeder_id, str) else None
        if feeder is None:
            raise ValueError(f"Transfer {passenger['id']} has no arriving feeder")
        ready = passenger.get("ready")
        if type(ready) is not int or not 0 <= ready <= config["horizon_seconds"]:
            raise ValueError(f"Transfer {passenger['id']} has an invalid ready second")
        if feeder["arrival"] > ready:
            raise ValueError(f"Transfer {passenger['id']} is ready before feeder arrival")
    rows = {kind: {} for kind in EVENT_ORDER if kind != "join"}
    joins = Counter()
    for event in events:
        kind = event["kind"]
        if kind == "join":
            joins[event["time"], event["route"]] += event["count"]
        else:
            vehicle = event["pre_action"]["vehicle"] if kind == "decide" else event["vehicle"]
            if vehicle in rows[kind]:
                raise ValueError("Duplicated vehicle event")
            rows[kind][vehicle] = event
    expected_joins = Counter((row["ready"], row["route"]) for row in passengers if row["kind"] in {"local", "transfer"})
    if joins != expected_joins or any(set(records) != set(cars) for records in rows.values()):
        raise ValueError("Missing passenger release or vehicle event")
    decisions = rows["decide"]
    capacity = config["capacity"]
    horizon = config["horizon_seconds"]
    riders = {}
    departures = {}
    for car_id, leave in sorted(rows["depart"].items(), key=lambda item: (item[1]["time"], item[0])):
        car = cars[car_id]
        start, end = car["arrival"], leave["time"]
        arrive, alight = rows["arrive"][car_id], rows["alight"][car_id]
        chosen = decisions[car_id]
        onboard = [row for row in passengers if row["from_vehicle"] == car_id]
        through = [row for row in onboard if row["kind"] == "through"]
        if (arrive["time"] != start or arrive["load"] != len(onboard) or len(onboard) > capacity
                or alight["time"] != start or alight["count"] != len(onboard) - len(through)):
            raise ValueError("Inbound counts disagree with evaluator arrivals")
        hold = end - start
        options = [row for row in evaluator["world"]["messages"] if row["route"] != car["route"]
                   and row["released"] <= start and cars[row["feeder"]]["arrival"] > start]
        message = max(options, key=lambda row: (row["generated"], row["feeder"]), default=None)
        prior_departures = [time for key, time in departures.items() if cars[key]["route"] == car["route"] and time < start]
        queued_at_start = [row for row in passengers if row["route"] == car["route"] and row["kind"] in {"local", "transfer"}
                           and row["ready"] <= start and (row["id"] not in riders or departures[riders[row["id"]]] >= start)]
        expected_view = {"time": start, "route": car["route"], "vehicle": car_id, "scheduled": car["scheduled"],
                         "through_load": len(through), "queue": len(queued_at_start),
                         "previous_departure": max(prior_departures, default=None),
                         "has_successor": car["index"] + 1 < config["vehicles_per_route"], "message": message}
        if (chosen["pre_action"] != expected_view or chosen["time"] != start or chosen["hold_seconds"] != hold
                or leave["hold_seconds"] != hold or hold not in config["holds_seconds"]):
            raise ValueError("Dispatch view or hold differs from independent replay")
        ready = sorted((row for row in passengers if row["route"] == car["route"] and row["kind"] in {"local", "transfer"}
                        and row["ready"] <= end and row["id"] not in riders), key=lambda row: (row["ready"], row["id"]))
        boarded = ready[:capacity - len(through)]
        board_event = rows["board"][car_id]
        if (board_event != {"time": end, "kind": "board", "vehicle": car_id, "route": car["route"],
                            "count": len(boarded), "remaining_queue": len(ready) - len(boarded)}
                or leave["load"] != len(through) + len(boarded)
                or leave["onboard_hold_passenger_seconds"] != len(through) * hold):
            raise ValueError("Seat assignment differs from independent replay")
        for row in through + boarded:
            riders[row["id"]] = car_id
        departures[car_id] = end
    queue = Counter(row["route"] for row in passengers if row["kind"] in {"local", "transfer"} and row["id"] not in riders)
    if public["terminal"] != {"departures": departures, "waiting": {route["id"]: queue[route["id"]] for route in config["routes"]}}:
        raise ValueError("Terminal public counters differ from independent replay")
    by_passenger = {}
    for row in passengers:
        vehicle = riders.get(row["id"])
        if row["kind"] == "alight":
            done, wait = row["ready"], 0
        elif vehicle is None:
            done, wait = None, horizon - row["ready"]
        else:
            done, wait = departures[vehicle] + cars[vehicle]["ride_seconds"], departures[vehicle] - row["ready"]
        if wait < 0 or (done is not None and done > horizon):
            raise ValueError("Negative wait or invalid completion")
        planned = row["planned_vehicle"]
        missed = planned is not None and (vehicle is None or cars[vehicle]["index"] > cars[planned]["index"])
        by_passenger[row["id"]] = {"vehicle": vehicle, "completed_at": done, "wait_seconds": wait,
                                    "missed_connection": missed, "unresolved": done is None}
    waits = sorted(row["wait_seconds"] for row in by_passenger.values())
    unresolved = sum(row["unresolved"] for row in by_passenger.values())
    penalty = unresolved * config["unresolved_penalty_seconds"]
    score = {"passengers": by_passenger, "passenger_count": len(passengers), "completed_count": len(passengers) - unresolved,
             "unresolved_count": unresolved, "total_passenger_seconds": sum(waits), "unresolved_penalty_seconds": penalty,
             "penalized_passenger_seconds": sum(waits) + penalty,
             "missed_transfers": sum(row["missed_connection"] for row in by_passenger.values()),
             "wait95_seconds": waits[math.ceil(0.95 * len(waits)) - 1] if waits else 0,
             "onboard_hold_passenger_seconds": sum(by_passenger[row["id"]]["wait_seconds"] for row in passengers if row["kind"] == "through")}
    onboard = score["onboard_hold_passenger_seconds"]
    public_costs = {"queue_passenger_seconds": sum(waits) - onboard, "onboard_hold_passenger_seconds": onboard,
                    "total_passenger_seconds": sum(waits)}
    if public_costs != public["costs"]:
        raise ValueError("Public costs differ from independent score")
    if score != evaluator["score"]:
        raise ValueError("Passenger accounting differs from independent score")
    return score


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for label in ("config", "public", "evaluator"):
        parser.add_argument(label, type=Path)
    args = parser.parse_args()
    config, public = args.config.read_bytes(), args.public.read_bytes()
    record, evaluator = json.loads(public), json.loads(args.evaluator.read_bytes())
    if sha256(config).hexdigest() != record["config_sha256"] or sha256(public).hexdigest() != evaluator["public_sha256"]:
        raise ValueError("Configuration or public trace digest differs")
    result = replay_score(json.loads(config), record, evaluator)
    print(json.dumps({key: val for key, val in result.items() if key != "passengers"}, sort_keys=True))


if __name__ == "__main__":
    main()
