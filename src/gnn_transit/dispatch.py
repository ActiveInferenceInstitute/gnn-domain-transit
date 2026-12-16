"""Hold rules using only the validated information available to dispatch."""

from dataclasses import dataclass

from .events import Config, Message

POLICIES = ("timetable", "headway", "transfer-aware")


@dataclass(frozen=True, slots=True)
class View:
    time: int
    route: str
    vehicle: str
    scheduled: int
    through_load: int
    queue: int
    previous_departure: int | None
    has_successor: bool
    message: Message | None

    @classmethod
    def from_public(cls, fields: dict, config: Config) -> "View":
        if set(fields) != set(cls.__dataclass_fields__):
            raise ValueError("Dispatch view contains missing or forbidden fields")
        numerics = ("time", "scheduled", "through_load", "queue")
        if (any(type(fields[key]) is not int or fields[key] < 0 for key in numerics)
                or fields["time"] > config.horizon_seconds or fields["through_load"] > config.capacity
                or fields["route"] not in {route.id for route in config.routes}
                or not isinstance(fields["vehicle"], str) or type(fields["has_successor"]) is not bool):
            raise ValueError("Invalid dispatch clock, route or load")
        previous = fields["previous_departure"]
        if previous is not None and (type(previous) is not int or not 0 <= previous <= fields["time"]):
            raise ValueError("Invalid previous departure")
        data = fields["message"]
        if data is None:
            return cls(**fields)
        if set(data) != set(Message.__dataclass_fields__):
            raise ValueError("Connecting message contains missing or forbidden fields")
        message = Message(**data)
        if (message.route == fields["route"] or message.route not in {route.id for route in config.routes}
                or any(type(x) is not int for x in (message.released, message.generated, message.eta_ready, message.estimate_count))
                or not 0 <= message.generated <= message.released <= fields["time"]
                or not 0 <= message.estimate_count <= config.capacity):
            raise ValueError("Invalid connecting message")
        return cls(**(fields | {"message": message}))


def at_least(config: Config, goal: int) -> int:
    return next((hold for hold in config.holds_seconds if hold >= goal), config.holds_seconds[-1])


def decide(config: Config, view: View, policy: str) -> tuple[int, float]:
    if policy not in POLICIES:
        raise ValueError(f"Unknown dispatch policy {policy}")
    timetable = at_least(config, view.scheduled - view.time)
    if policy == "timetable":
        return timetable, 0.
    if policy == "headway":
        target = view.scheduled if view.previous_departure is None else view.previous_departure + config.headway_seconds
        return at_least(config, target - view.time), 0.
    message = view.message
    if message is None or view.time - message.generated > config.message_max_age_seconds:
        return timetable, 0.
    room = max(0, config.capacity - view.through_load - view.queue)
    group = min(room, message.estimate_count)
    already_waiting = min(view.queue, config.capacity - view.through_load)
    error = config.eta_error_seconds
    low = message.eta_ready - error
    def catch(hold: int) -> float:
        return max(0., min(1., (view.time + hold - low + 1) / (2 * error + 1)))
    baseline = catch(timetable)
    next_wait = config.headway_seconds if view.has_successor else config.horizon_seconds - view.time
    best, best_gain = timetable, 0.
    for hold in config.holds_seconds:
        if hold > timetable:
            gain = (catch(hold) - baseline) * group * next_wait - (view.through_load + already_waiting) * (hold - timetable)
            if gain > best_gain:
                best, best_gain = hold, gain
    return best, best_gain
