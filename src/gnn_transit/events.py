"""Typed interchange fixture and paired passenger and vehicle event generator."""

from dataclasses import dataclass
import math
import random


@dataclass(frozen=True, slots=True)
class Route:
    id: str
    first_arrival_seconds: int
    ride_seconds: int
    transfer_probability: float
    local_wave: int


@dataclass(frozen=True, slots=True)
class Config:
    schema: str
    stop: str
    horizon_seconds: int
    headway_seconds: int
    vehicles_per_route: int
    capacity: int
    holds_seconds: tuple[int, ...]
    arrival_jitter_seconds: int
    ride_jitter_seconds: int
    walk_seconds: int
    message_lag_seconds: int
    message_max_age_seconds: int
    message_lead_seconds: int
    eta_error_seconds: int
    unresolved_penalty_seconds: int
    routes: tuple[Route, ...]


@dataclass(frozen=True, slots=True)
class Vehicle:
    id: str
    route: str
    index: int
    scheduled: int
    arrival: int
    ride_seconds: int


@dataclass(frozen=True, slots=True)
class Passenger:
    id: str
    kind: str
    ready: int
    from_vehicle: str | None
    route: str | None
    planned_vehicle: str | None


@dataclass(frozen=True, slots=True)
class Message:
    feeder: str
    route: str
    generated: int
    released: int
    eta_ready: int
    estimate_count: int


@dataclass(frozen=True, slots=True)
class World:
    vehicles: tuple[Vehicle, ...]
    passengers: tuple[Passenger, ...]
    messages: tuple[Message, ...]
    passenger_seed: int
    travel_seed: int


def load_config(record: dict) -> Config:
    if set(record) != set(Config.__dataclass_fields__) or record["schema"] != "gnn-transit/interchange-v1":
        raise ValueError("Unsupported interchange schema or fields")
    required = {"horizon_seconds": 3600, "headway_seconds": 600, "vehicles_per_route": 3, "capacity": 20}
    if any(type(record[key]) is not int or record[key] != value for key, value in required.items()):
        raise ValueError("Invalid horizon, cadence, fleet or capacity")
    holds = tuple(record["holds_seconds"])
    if holds != (0, 30, 60) or any(type(value) is not int for value in holds):
        raise ValueError("Hold menu must be 0, 30, 60 seconds")
    integers = set(Config.__dataclass_fields__) - {"schema", "stop", "routes", "holds_seconds"}
    if any(type(record[key]) is not int or record[key] < 0 for key in integers):
        raise ValueError("Invalid clock or nonnegative cost")
    if (not isinstance(record["stop"], str) or not record["stop"] or record["eta_error_seconds"] == 0
            or record["message_lag_seconds"] > record["message_max_age_seconds"]
            or record["headway_seconds"] <= 2 * record["arrival_jitter_seconds"] + max(holds)):
        raise ValueError("Inconsistent arrival/message clock")
    routes = tuple(Route(**row) for row in record["routes"])
    if len(routes) != 2 or len({route.id for route in routes}) != 2:
        raise ValueError("Expected two distinct routes")
    for route in routes:
        first = route.first_arrival_seconds
        last = first + (record["vehicles_per_route"] - 1) * record["headway_seconds"]
        latest = last + record["arrival_jitter_seconds"] + max(holds)
        if (not isinstance(route.id, str) or not route.id or any(type(x) is not int for x in
                (first, route.ride_seconds, route.local_wave))
                or not 0 <= route.transfer_probability <= 1 or route.local_wave < 0
                or first < max(200, record["arrival_jitter_seconds"], record["message_lead_seconds"])
                or route.ride_seconds <= record["ride_jitter_seconds"]
                or latest + max(route.ride_seconds + record["ride_jitter_seconds"], record["walk_seconds"]) > record["horizon_seconds"]):
            raise ValueError(f"Invalid demand or travel at route {route.id}")
    return Config(**(record | {"holds_seconds": holds, "routes": routes}))


def generate(config: Config, seed: int) -> World:
    # Keep signed replay seeds and stream identifiers distinct for Random.
    index = 2 * seed if seed >= 0 else -2 * seed - 1
    passenger_seed, travel_seed = 2 * index, 2 * index + 1
    demand = random.Random(passenger_seed)
    travel = random.Random(travel_seed)
    vehicles = []
    for route in config.routes:
        for index in range(config.vehicles_per_route):
            scheduled = route.first_arrival_seconds + index * config.headway_seconds
            actual = scheduled + travel.randint(-config.arrival_jitter_seconds, config.arrival_jitter_seconds)
            onward = route.ride_seconds + travel.randint(-config.ride_jitter_seconds, config.ride_jitter_seconds)
            vehicles.append(Vehicle(f"{route.id}-{index + 1}", route.id, index, scheduled, actual, onward))
    passengers = []
    messages = []
    routes = {route.id: route for route in config.routes}
    for vehicle in vehicles:
        route = routes[vehicle.route]
        connection = next(key for key in routes if key != route.id)
        planned = next((row.id for row in vehicles if row.route == connection and
                        row.scheduled >= vehicle.scheduled + config.walk_seconds), None)
        n_transfer = 0
        aboard = demand.randint(config.capacity // 2, config.capacity)
        for index in range(aboard):
            draw = demand.random()
            if draw < route.transfer_probability:
                kind, to_route = "transfer", connection
                n_transfer += 1
            elif (draw - route.transfer_probability) < (1 - route.transfer_probability) * 0.35:
                kind, to_route = "alight", None
            else:
                kind, to_route = "through", route.id
            ready = vehicle.arrival + (config.walk_seconds if kind == "transfer" else 0)
            passengers.append(Passenger(f"{vehicle.id}-in-{index:02}", kind, ready,
                                        vehicle.id, to_route, planned if kind == "transfer" else None))
        for index in range(route.local_wave):
            ready = min(config.horizon_seconds, vehicle.scheduled + demand.randint(-180, 120))
            passengers.append(Passenger(f"{vehicle.id}-local-{index:02}", "local", ready, None, route.id, None))
        generated = vehicle.scheduled - config.message_lead_seconds
        eta = vehicle.arrival + config.walk_seconds + travel.randint(-config.eta_error_seconds, config.eta_error_seconds)
        count = max(0, min(config.capacity, n_transfer + demand.randint(-2, 2)))
        messages.append(Message(vehicle.id, vehicle.route, generated, generated + config.message_lag_seconds, eta, count))
    return World(tuple(vehicles), tuple(passengers), tuple(messages), passenger_seed, travel_seed)


def percentile95(values: list[int]) -> int:
    return sorted(values)[math.ceil(0.95 * len(values)) - 1] if values else 0
