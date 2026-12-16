"""A bus-major schedule reconstruction with separate platform and on-board accounts."""
from itertools import pairwise
from random import Random
from statistics import fmean


def generate(seed, p):
    grid = range(p["segment"]-p["dwell_base"]-p["shock"],
                 p["segment"]-p["dwell_base"]+p["shock"]+1)
    trips = [Random(f"trip/{bus}/{seed}").choices(grid,k=p["stops"]) for bus in range(p["buses"])]
    return dict(segment_times=[list(x) for x in zip(*trips, strict=True)])


def score(world, decision, p):
    h, s = p["headway"], p["segment"]
    times = [[(j+1)*s-h] for j in range(p["stops"])]
    onboard = 0
    for bus in range(p["buses"]):
        clock = bus*h
        for j, ledger in enumerate(times):
            dwell_start = max(ledger[-1], clock + world["segment_times"][j][bus])
            boardings = (dwell_start-ledger[-1])*p["demand"]
            hold = decision["holds"][j][bus]
            if not 0 <= hold <= p["hold_cap"]:
                raise ValueError("hold outside permissible range")
            clock = dwell_start+p["dwell_base"]+round(boardings*p["dwell_per_rider"])+hold
            ledger.append(clock)
            onboard += p["through"]*hold
    platform, offsets, late = 0., [], 0
    for times_at_stop in times:
        end = times_at_stop[0] + (p["buses"]+1)*h
        boundaries = [x for x in times_at_stop if x < end] + [end]
        for a,b in pairwise(boundaries):
            # Constant demand times duration times the mean remaining wait.
            platform += (b-a)*p["demand"]*((b-a)/2)
        offsets.extend(abs(b-a-h) for a,b in pairwise(times_at_stop[1:]))
        late += sum(t>end for t in times_at_stop[1:])
    return dict(score=platform+onboard, recovery=fmean(offsets) if offsets else 0.,
                platform=platform, onboard=onboard, late_departures=late)


def diagnostics(op):
    out = {}
    for dwell in (0., 1.8, 3.):
        for shock in (0, 65):
            p = op.SPEC["parameters"] | dict(dwell_per_rider=dwell, shock=shock)
            effects = []
            for seed in range(10000, 10032):
                w = generate(seed,p)
                obs = op.observe(w,p)
                a,b = [score(w,op.decide(obs,p,op.SPEC[k]),p) for k in ("baseline","proposal")]
                effects.append([a[k]-b[k] for k in ("platform","onboard","recovery")])
            for label, values in zip(("platform","onboard","gap"),zip(*effects)):
                out[f"{label}_gain_dwell_tenths{round(dwell*10)}_shock{shock}"] = fmean(values)
    if out["gap_gain_dwell_tenths0_shock0"] != 0:
        raise ArithmeticError("undisturbed timetable must coincide")
    return out
