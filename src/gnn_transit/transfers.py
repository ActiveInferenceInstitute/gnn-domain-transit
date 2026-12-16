"""FIFO seat allocation, passenger accounting and the discrete-event replay."""

from collections import defaultdict
from dataclasses import asdict
import heapq

from .dispatch import POLICIES, View, decide
from .events import Config, Passenger, Vehicle, World, percentile95


def board(queue: list[Passenger], time: int, seats: int) -> tuple[Passenger, ...]:
    if time < 0 or seats < 0:
        raise ValueError("Negative time or capacity")
    return tuple(sorted((person for person in queue if person.ready <= time), key=lambda person: (person.ready, person.id))[:seats])


def score(config: Config, passengers: tuple[Passenger, ...], vehicles: tuple[Vehicle, ...],
          departures: dict[str, int], assigned: dict[str, str]) -> dict:
    index = {row.id: row for row in vehicles}
    records = {}
    for person in passengers:
        boarded = assigned.get(person.id)
        if person.kind == "alight":
            departure = person.ready
            completed = person.ready
        elif boarded is None:
            departure = config.horizon_seconds
            completed = None
        else:
            departure = departures[boarded]
            completed = departure + index[boarded].ride_seconds
        wait = departure - person.ready
        if wait < 0 or (completed is not None and completed > config.horizon_seconds):
            raise ValueError("Passenger chronology disagrees with the horizon")
        missed = person.planned_vehicle is not None and (
            boarded is None or index[boarded].index > index[person.planned_vehicle].index
        )
        records[person.id] = {"vehicle": boarded, "completed_at": completed, "wait_seconds": wait,
                              "missed_connection": missed, "unresolved": completed is None}
    if len(records) != len(passengers):
        raise ValueError("Passenger IDs must be unique")
    unresolved = sum(row["unresolved"] for row in records.values())
    total = sum(row["wait_seconds"] for row in records.values())
    return {"passengers": records, "passenger_count": len(passengers),
            "completed_count": len(passengers) - unresolved, "unresolved_count": unresolved,
            "total_passenger_seconds": total, "unresolved_penalty_seconds": unresolved * config.unresolved_penalty_seconds,
            "penalized_passenger_seconds": total + unresolved * config.unresolved_penalty_seconds,
            "missed_transfers": sum(row["missed_connection"] for row in records.values()),
            "wait95_seconds": percentile95([row["wait_seconds"] for row in records.values()]),
            "onboard_hold_passenger_seconds": sum(records[p.id]["wait_seconds"] for p in passengers if p.kind == "through")}


def run(config: Config, world: World, policy: str, *, decision_rule=decide) -> tuple[dict, dict]:
    if policy not in POLICIES:
        raise ValueError(f"Unknown dispatch policy {policy}")
    arrivals = defaultdict(list)
    inbound = defaultdict(list)
    joining = defaultdict(list)
    for vehicle in world.vehicles:
        arrivals[vehicle.arrival].append(vehicle)
    for person in world.passengers:
        if person.from_vehicle is not None:
            inbound[person.from_vehicle].append(person)
        if person.kind in {"local", "transfer"}:
            joining[person.ready].append(person)
    moments = list(set(arrivals) | set(joining))
    heapq.heapify(moments)
    pending = set(moments)
    due = defaultdict(list)
    waiting = {route.id: [] for route in config.routes}
    departures: dict[str, int] = {}
    last_departure: dict[str, int] = {}
    arrived = set()
    assigned = {}
    events = []
    previous_time = 0
    queue_cost = 0
    onboard_cost = 0
    while moments:
        time = heapq.heappop(moments)
        pending.remove(time)
        if not 0 <= time <= config.horizon_seconds:
            raise ValueError("Event time outside operating horizon")
        queue_cost += (time - previous_time) * sum(map(len, waiting.values()))
        previous_time = time
        arriving = sorted(arrivals[time], key=lambda vehicle: vehicle.id)
        arrived.update(vehicle.id for vehicle in arriving)
        for vehicle in arriving:
            occupants = inbound[vehicle.id]
            if len(occupants) > config.capacity:
                raise ValueError("Inbound vehicle exceeds capacity")
            events.append({"time": time, "kind": "arrive", "route": vehicle.route,
                           "vehicle": vehicle.id, "load": len(occupants)})
        for vehicle in arriving:
            off = sum(row.kind != "through" for row in inbound[vehicle.id])
            events.append({"time": time, "kind": "alight", "route": vehicle.route, "vehicle": vehicle.id, "count": off})
        for person in joining[time]:
            waiting[person.route].append(person)
        for route in waiting:
            count = sum(row.route == route for row in joining[time])
            if count:
                events.append({"time": time, "kind": "join", "route": route, "count": count})
        for vehicle in arriving:
            candidates = [message for message in world.messages if message.route != vehicle.route
                          and message.released <= time and message.feeder not in arrived]
            message = max(candidates, key=lambda row: (row.generated, row.feeder), default=None)
            load = sum(row.kind == "through" for row in inbound[vehicle.id])
            view = View(time, vehicle.route, vehicle.id, vehicle.scheduled, load, len(waiting[vehicle.route]),
                        last_departure.get(vehicle.route), vehicle.index + 1 < config.vehicles_per_route, message)
            raw = asdict(view)
            hold, expected = decision_rule(config, View.from_public(raw, config), policy)
            if hold not in config.holds_seconds:
                raise ValueError("Dispatch decision is outside the configured hold menu")
            departure = time + hold
            events.append({"time": time, "kind": "decide", "pre_action": raw, "hold_seconds": hold,
                           "estimated_net_savings_seconds": expected})
            due[departure].append(vehicle)
            if departure > time and departure not in pending:
                heapq.heappush(moments, departure)
                pending.add(departure)
        leaving = []
        for vehicle in sorted(due[time], key=lambda row: row.id):
            through = tuple(person for person in inbound[vehicle.id] if person.kind == "through")
            boarded = board(waiting[vehicle.route], time, config.capacity - len(through))
            ids = {row.id for row in boarded}
            waiting[vehicle.route] = [row for row in waiting[vehicle.route] if row.id not in ids]
            assigned.update((row.id, vehicle.id) for row in (*through, *boarded))
            departures[vehicle.id] = last_departure[vehicle.route] = time
            events.append({"time": time, "kind": "board", "vehicle": vehicle.id, "route": vehicle.route,
                           "count": len(boarded), "remaining_queue": len(waiting[vehicle.route])})
            onboard_hold = len(through) * (time - vehicle.arrival)
            onboard_cost += onboard_hold
            leaving.append({"time": time, "kind": "depart", "vehicle": vehicle.id, "route": vehicle.route,
                           "load": len(boarded) + len(through), "hold_seconds": time - vehicle.arrival,
                           "onboard_hold_passenger_seconds": onboard_hold})
        events.extend(leaving)
    queue_cost += (config.horizon_seconds - previous_time) * sum(map(len, waiting.values()))
    evaluation = score(config, world.passengers, world.vehicles, departures, assigned)
    public = {"schema": "gnn-transit/public-v1", "policy": policy, "time_unit": "second", "stop": config.stop,
              "horizon_seconds": config.horizon_seconds, "capacity": config.capacity, "events": events,
              "costs": {"queue_passenger_seconds": queue_cost, "onboard_hold_passenger_seconds": onboard_cost,
                        "total_passenger_seconds": queue_cost + onboard_cost},
              "terminal": {"departures": departures, "waiting": {route: len(queue) for route, queue in waiting.items()}}}
    hidden = {"schema": "gnn-transit/evaluator-v1", "world": asdict(world), "score": evaluation}
    return public, hidden
