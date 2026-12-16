"""Primary-study decision policies. Only the GNN observation branch reaches these kernels."""

from itertools import product

import jax

from jax import lax

import jax.numpy as jnp

import numpy as np

jax.config.update("jax_enable_x64", True)

def _batch(fn, *values):
    arrays = jax.jit(jax.vmap(fn))(*(jnp.asarray(v) for v in values))
    return jax.tree.map(lambda v: np.asarray(v).tolist(), arrays)

def transit(rows, p, proposed):
    events = [
        [
            [f["opening"][k] for k in ("ready", "transfer", "through", "message")]
            for f in o["frames"]
        ]
        for o in rows
    ]
    seats = p["successor_capacity"]

    def advance(queue, event):
        ready, transfer, through, message = event
        sensitivity = p["message_accuracy"]
        high = p["late_rate"] * jnp.where(message, sensitivity, 1 - sensitivity)
        low = (1 - p["late_rate"]) * jnp.where(message, 1 - sensitivity, sensitivity)
        prob = jnp.where(
            high + low > 0, high / jnp.where(high + low > 0, high + low, 1), p["late_rate"]
        )
        gap = prob * p["long_gap"] + (1 - prob) * p["short_gap"] if proposed else p["nominal"]
        free = p["capacity"] - through
        old = jnp.minimum(queue, free)

        def consider(hold):
            caught = jnp.where(ready <= hold, jnp.minimum(transfer, free - old), 0)
            waiting = queue - old + transfer - caught
            boarded = jnp.minimum(seats, waiting)
            carry = waiting - boarded
            # Sum the integer staircase wait for complete and partial departure groups.
            groups, tail = jnp.divmod(carry, seats)
            clearance = (
                carry * p["nominal"]
                + (seats * (groups * (groups - 1) // 2) + groups * tail) * p["cycle"]
            )
            loss = (
                (through + old + caught) * hold
                + boarded * gap
                + carry * p["cycle"]
                - transfer * ready
                + clearance
            )
            return loss, carry

        holds = jnp.array([0, p["hold"]])
        costs, queues = jax.vmap(consider)(holds)
        best = jnp.argmin(costs)
        return queues[best], holds[best]

    # Queue size depends on seat counts and readiness. The actual closing
    # gap influences cost only and is never consumed by this policy.
    return [dict(holds=h) for h in _batch(lambda x: lax.scan(advance, 0, x)[1], events)]

KERNELS = {"transit": transit}
