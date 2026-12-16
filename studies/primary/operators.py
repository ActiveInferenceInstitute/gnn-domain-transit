"""Capacity-constrained interchange with two possible successor gaps."""

from random import Random

SPEC = dict(
    name="Transfer holding with successor uncertainty",
    question="When does a noisy successor forecast improve holds across a recurring capacity-constrained queue?",
    unit="accrued passenger-seconds per interchange episode",
    direction="min", baseline="nominal_gap", proposal="forecast_gap",
    latent="successor_gaps", observation="dispatch_message_and_queue", action="hold_schedule",
    mechanism="Update the two-point successor law from a noisy dispatch message and retain capacity overflow.",
    stress="More riders and less successor capacity propagate missed boardings across cycles.",
    recovery="Additional passenger-seconds needed to clear the terminal queue.",
    limitation="A shared transfer readiness is known, and successor vehicles follow exogenous service times.",
    parameters=dict(cycles=8, cycle=600, capacity=12, successor_capacity=8, hold=35,
                    short_gap=120, long_gap=470, nominal=300, late_rate=0.55,
                    message_accuracy=0.85, transfer_max=13, through_max=10),
    settings=dict(development=dict(message_accuracy=0.60, transfer_max=10),
                  mechanism=dict(), stress=dict(capacity=10, successor_capacity=4,
                                                  transfer_max=18, late_rate=0.70)),
)


def generate(seed, p):
    rng = Random(seed)
    events = []
    for _ in range(p["cycles"]):
        late = rng.random() < p["late_rate"]
        reports_late = late if rng.random() < p["message_accuracy"] else not late
        events.append(dict(message=reports_late, gap=p["long_gap"] if late else p["short_gap"],
                           ready=rng.randint(1, 2 * p["hold"]),
                           transfer=rng.randint(1, p["transfer_max"]),
                           through=rng.randint(0, min(p["through_max"], p["capacity"]))))
    return dict(events=events)


def observe(world, p):
    # The exogenous realized gap is released at successor departure. The policy
    # only sees it through the previous cycle's observed residual queue.
    return dict(frames=[dict(opening={k: row[k] for k in ("message", "ready", "transfer", "through")},
                             closing_gap=row["gap"]) for row in world["events"]])


def step(queue, opening, gap, hold, p):
    ready, transfer, through = (opening[k] for k in ("ready", "transfer", "through"))
    seats = p["capacity"] - through
    first_old = min(queue, seats)
    first_new = min(transfer, seats - first_old) if ready <= hold else 0
    old_left = queue - first_old
    new_left = transfer - first_new
    next_old = min(old_left, p["successor_capacity"])
    next_new = min(new_left, p["successor_capacity"] - next_old)
    residual_old = old_left - next_old
    residual_new = new_left - next_new
    cost = ((through + first_old) * hold + first_new * (hold - ready)
            + next_old * gap + next_new * (gap - ready)
            + residual_old * p["cycle"] + residual_new * (p["cycle"] - ready))
    return residual_old + residual_new, cost


def clearance(queue, p):
    return sum(p["nominal"] + rank // p["successor_capacity"] * p["cycle"]
               for rank in range(queue))


def _choose(queue, opening, p, arm):
    if arm == "nominal_gap":
        law = [(1.0, p["nominal"])]
    else:
        sensitivity = p["message_accuracy"]
        true_weight = p["late_rate"] * (sensitivity if opening["message"] else 1 - sensitivity)
        false_weight = (1 - p["late_rate"]) * (1 - sensitivity if opening["message"] else sensitivity)
        late = true_weight / (true_weight + false_weight) if true_weight + false_weight else p["late_rate"]
        law = [(late, p["long_gap"]), (1 - late, p["short_gap"])]

    def cost(hold):
        loss = 0.0
        for mass, gap in law:
            carry, accrued = step(queue, opening, gap, hold, p)
            # Use the same bounded-service continuation approximation in both arms.
            loss += mass * (accrued + clearance(carry, p))
        return loss

    return min((0, p["hold"]), key=cost)


def decide(obs, p, arm):
    queue, holds = 0, []
    for frame in obs["frames"]:
        opening = frame["opening"]
        chosen = _choose(queue, opening, p, arm)
        holds.append(chosen)
        queue, _ = step(queue, opening, frame["closing_gap"], chosen, p)
    return dict(holds=holds)


def score(world, decision, p):
    queue, spent = 0, 0
    for event, hold in zip(world["events"], decision["holds"]):
        queue, increment = step(queue, event, event["gap"], hold, p)
        spent += increment
    return dict(score=spent, recovery=clearance(queue, p))
