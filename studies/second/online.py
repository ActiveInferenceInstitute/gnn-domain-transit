"""Dispatch buses in decision-clock order, including overlapping stops."""

from heapq import heappop, heappush

POLICY_PARAMETERS = ("headway", "segment", "hold_cap")


def decide(view, p, arm):
    if arm == "headway_hold":
        target = view["previous"] + p["headway"]
    else:
        target = (view["stop"] + 1) * p["segment"] + view["bus"] * p["headway"]
    return min(p["hold_cap"], max(0, target - view["ready"]))


def play(world, p, arm, choose):
    stops, buses = p["stops"], p["buses"]
    holds = [[None] * buses for _ in range(stops)]
    departed = {}
    pending = []

    def schedule(stop, bus):
        # Both the incoming trip and the preceding departure must be known.
        # Future events stay in the simulator, even for another bus at this stop.
        if stop >= stops or bus >= buses:
            return
        start = departed.get((stop - 1, bus)) if stop else bus * p["headway"]
        previous = (
            departed.get((stop, bus - 1)) if bus else (stop + 1) * p["segment"] - p["headway"]
        )
        if start is None or previous is None:
            return
        arrival = max(start + world["segment_times"][stop][bus], previous)
        waiting = (arrival - previous) * p["demand"]
        ready = arrival + p["dwell_base"] + round(waiting * p["dwell_per_rider"])
        heappush(pending, (ready, stop, bus, arrival, previous))

    schedule(0, 0)
    while pending:
        ready, stop, bus, arrival, previous = heappop(pending)
        hold = choose(dict(stop=stop, bus=bus, arrival=arrival, previous=previous, ready=ready))
        if type(hold) is not int or not 0 <= hold <= p["hold_cap"]:
            raise ValueError("invalid platform hold")
        holds[stop][bus] = hold
        departed[stop, bus] = ready + hold
        schedule(stop + 1, bus)
        schedule(stop, bus + 1)
    return dict(holds=holds)
