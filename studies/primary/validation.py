"""Absolute rider arrival/departure ledger with explicit terminal service."""
from collections import deque
from random import Random
from statistics import fmean


def generate(seed, p):
    gap, alert, arrival, group, aboard = (Random(f"transfer/{i}/{seed}") for i in range(5))
    n = p["cycles"]
    delays = [gap.random() < p["late_rate"] for _ in range(n)]
    events = [dict(gap=p["long_gap" if late else "short_gap"],
                   message=late ^ (alert.random() >= p["message_accuracy"]),
                   ready=arrival.randrange(1, 1 + 2*p["hold"]),
                   transfer=group.randrange(1, p["transfer_max"]+1),
                   through=aboard.randrange(1 + min(p["through_max"],p["capacity"])))
              for late in delays]
    return dict(events=events)


def score(world, decision, p):
    queue = deque()
    source = boarded = through = waited = 0
    for t, (row, hold) in enumerate(zip(world["events"],decision["holds"],strict=True)):
        if hold not in (0,p["hold"]):
            raise ValueError("invalid hold")
        opening = t*p["cycle"]
        source += row["transfer"]
        queue.extend([opening+row["ready"]]*row["transfer"])
        through += row["through"]*hold
        for at, seats in ((opening+hold,p["capacity"]-row["through"]),
                          (opening+row["gap"],p["successor_capacity"])):
            for _ in range(seats):
                if not queue or queue[0] > at:
                    break
                waited += at - queue.popleft()
                boarded += 1
    if source != boarded + len(queue):
        raise ArithmeticError("passenger imbalance")
    horizon = len(world["events"])*p["cycle"]
    waited += sum(horizon-ready for ready in queue)
    residual, extra, delay = len(queue), 0, p["nominal"]
    while queue:
        for _ in range(min(len(queue),p["successor_capacity"])):
            extra += delay
            queue.popleft()
        delay += p["cycle"]
    return dict(score=through+waited, recovery=extra, terminal_riders=residual,
                accrued_transfer=waited, onboard=through, total_to_clear=through+waited+extra)


def diagnostics(op):
    out = {}
    for cap in (4, 8):
        for accuracy in (.5, .85, 1.):
            p = op.SPEC["parameters"] | dict(message_accuracy=accuracy,successor_capacity=cap)
            accrued, cleared = [], []
            for seed in range(10000,10032):
                w = generate(seed,p)
                obs = op.observe(w,p)
                a,b = [score(w,op.decide(obs,p,op.SPEC[arm]),p) for arm in ("baseline","proposal")]
                accrued.append(a["score"]-b["score"])
                cleared.append(a["total_to_clear"]-b["total_to_clear"])
            tag = f"seats{cap}_accuracy{round(accuracy*100)}"
            out[f"accrued_gain_{tag}"] = fmean(accrued)
            out[f"clearance_inclusive_gain_{tag}"] = fmean(cleared)
    return out
