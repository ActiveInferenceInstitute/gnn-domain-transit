"""Release one dispatch message and residual queue before each hold."""

from .operators import _choose, step

POLICY_PARAMETERS = (
    "capacity",
    "successor_capacity",
    "cycle",
    "hold",
    "nominal",
    "message_accuracy",
    "late_rate",
    "long_gap",
    "short_gap",
)


def decide(view, p, arm):
    return _choose(view["queue"], view["opening"], p, arm)


def play(world, p, arm, choose):
    queue = 0
    holds = []
    for cycle, event in enumerate(world["events"]):
        opening = {k: event[k] for k in ("message", "ready", "transfer", "through")}
        hold = choose(dict(cycle=cycle, queue=queue, opening=opening))
        if type(hold) is not int or hold not in (0, p["hold"]):
            raise ValueError("invalid transfer hold")
        holds.append(hold)
        # The realized gap belongs to settlement, after the action is committed.
        queue, _ = step(queue, opening, event["gap"], hold, p)
    return dict(holds=holds)
