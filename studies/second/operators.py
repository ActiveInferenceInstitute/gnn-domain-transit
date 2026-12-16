"""Stop-level headway feedback with fluid arrivals and demand-dependent dwell."""

from random import Random

SPEC = dict(
    name="Headway holding against demand-induced bunching",
    question="Does headway regulation offset the arrival-load dwell feedback after a running-time shock?",
    unit="platform and holding passenger-seconds per corridor",
    direction="min", baseline="timetable_hold", proposal="headway_hold",
    latent="running_time_shocks", observation="platform_arrival_and_preceding_departure", action="stop_holds",
    mechanism="Holding uses the previous departure and thereby responds to unequal headways during a disturbance.",
    stress="Higher point demand, running-time shocks and dwell per rider amplify bunching.",
    recovery="Mean absolute deviation of internal departure gaps from the nominal headway.",
    limitation="One corridor with fluid arrivals, a reference departure and no overtaking omits network responses.",
    parameters=dict(stops=6, buses=4, headway=180, segment=340, demand=0.06,
                    dwell_base=5, dwell_per_rider=1.8, shock=42, hold_cap=100,
                    through=5),
    settings=dict(development=dict(shock=12), mechanism=dict(),
                  stress=dict(demand=0.105, dwell_per_rider=3, shock=65)),
)


def generate(seed, p):
    rng = Random(seed)
    segments = [[p["segment"] - p["dwell_base"] + rng.randint(-p["shock"], p["shock"])
                 for _ in range(p["buses"])] for _ in range(p["stops"])]
    return dict(segment_times=segments)


def observe(world, p):
    # Travel events are released on reaching the next platform. Decisions use
    # reconstructed arrival timestamps, with no forecast of unrealized segments.
    return dict(travel_events=[list(row) for row in world["segment_times"]])


def _run(segments, p, arm=None, prescribed=None):
    nominal = p["headway"]
    clocks = [index * nominal for index in range(p["buses"])]
    total_wait, gap_error, holds = 0.0, 0, []
    for stop, row in enumerate(segments):
        base = (stop + 1) * p["segment"]
        previous = start = base - nominal
        horizon = base + p["buses"] * nominal
        scored_until = start
        stop_holds = []
        for bus, travel in enumerate(row):
            # The platform gate prevents a follower from overtaking its predecessor.
            arrivals = max(clocks[bus] + travel, previous)
            waiting = (arrivals - previous) * p["demand"]
            pre_hold = arrivals + p["dwell_base"] + round(waiting * p["dwell_per_rider"])
            if prescribed is None:
                desired = previous + nominal if arm == "headway_hold" else base + bus * nominal
                hold = min(p["hold_cap"], max(0, desired - pre_hold))
            else:
                hold = prescribed[stop][bus]
            departure = pre_hold + hold
            cutoff = min(departure, horizon)
            # Integrate the fluid waiting triangle over the evaluation interval.
            total_wait += p["demand"] * (cutoff - scored_until) ** 2 / 2
            total_wait += p["through"] * hold
            scored_until = cutoff
            if bus:
                gap_error += abs(departure - previous - nominal)
            previous = clocks[bus] = departure
            stop_holds.append(hold)
        total_wait += p["demand"] * (horizon - scored_until) ** 2 / 2
        holds.append(stop_holds)
    count = p["stops"] * (p["buses"] - 1)
    return holds, total_wait, gap_error / count if count else 0.0


def decide(obs, p, arm):
    holds, _, _ = _run(obs["travel_events"], p, arm=arm)
    return dict(holds=holds)


def score(world, decision, p):
    _, spent, error = _run(world["segment_times"], p, prescribed=decision["holds"])
    return dict(score=spent, recovery=error)
