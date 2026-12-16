"""Pure, batched JAX policies. Kernels consume only observations and disclosed parameters."""

from itertools import product

import jax

import jax.numpy as jnp

from jax import lax

jax.config.update("jax_enable_x64", True)

def as_float(x):
    return jnp.asarray(x, dtype=jnp.float64)

def batched(fn, *inputs):
    """Map observations over the seed axis, holding policy settings fixed."""
    values = jax.jit(jax.vmap(fn))(*inputs)
    return jax.device_get(values).tolist()

def transit(rows, p, proposed):
    nominal = p["headway"]

    def policy(events):
        def stop(clocks, item):
            k, travel = item
            base = (k + 1) * p["segment"]

            def bus(previous, value):
                i, start, segment_time = value
                arrival = jnp.maximum(start + segment_time, previous)
                waiting = (arrival - previous) * p["demand"]
                pre = (
                    arrival
                    + p["dwell_base"]
                    + jnp.rint(waiting * p["dwell_per_rider"]).astype(jnp.int64)
                )
                target = previous + nominal if proposed else base + i * nominal
                hold = jnp.clip(target - pre, 0, p["hold_cap"])
                return pre + hold, (pre + hold, hold)

            _, (end, holds) = lax.scan(bus, base - nominal, (jnp.arange(p["buses"]), clocks, travel))
            return end, holds

        initial = jnp.arange(p["buses"]) * nominal
        return lax.scan(stop, initial, (jnp.arange(p["stops"]), events))[1]

    x = jnp.asarray([o["travel_events"] for o in rows], dtype=jnp.int64)
    return [{"holds": v} for v in batched(policy, x)]

KERNELS = {"transit": transit}
