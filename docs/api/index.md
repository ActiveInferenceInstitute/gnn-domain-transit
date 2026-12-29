# Transit interchange API

Run these Python entry points from the checkout for synthetic interchange replay. Their interfaces may change between revisions. Start with [the interchange fixture](../../fixtures/small.json).

## Fixture and seeded replay

- [`events.load_config(record)`](../../src/gnn_transit/events.py#L76) takes a decoded fixture dictionary and returns a `Config` with `Route` records. It requires the exact `gnn-transit/interchange-v1` fields, two distinct routes, a 3,600-second horizon, 600-second headways, three buses per route, 20 seats and the `(0, 30, 60)` hold menu. It also checks clock, message and travel bounds.
- [`events.generate(config, seed)`](../../src/gnn_transit/events.py#L109) takes a signed integer seed and returns a `World` with vehicle, passenger and message tuples and separate `passenger_seed` and `travel_seed` identifiers. Reuse the same world to compare policies on identical arrivals, demand and estimates.
- [`experiment.run(config, world, policy, *, decision_rule=dispatch.decide)`](../../experiment.py#L89) returns `(public, evaluator)` dictionaries in memory. It rejects unknown policies, callback holds outside the menu, out-of-horizon events and over-capacity inbound vehicles. The `gnn-transit/public-v1` record contains ordered `events`, aggregate `costs` and `terminal` departures and waiting counts. The `gnn-transit/evaluator-v1` record contains `world` and `score`. Keep it out of dispatch inputs.

## Dispatch view and transfer feasibility

[`dispatch.View.from_public(fields, config)`](../../src/gnn_transit/dispatch.py#L23) expects exactly `time`, `route`, `vehicle`, `scheduled`, `through_load`, `queue`, `previous_departure`, `has_successor` and `message`. It checks clock and load bounds, route membership and that a previous departure, if supplied, is no later than `time`. `message` is `None` or a dictionary with exactly `feeder`, `route`, `generated`, `released`, `eta_ready` and `estimate_count`. It must be from the other route, be released by decision time and report a count within capacity. Replay selects the latest generated released estimate from a feeder that has not arrived. The view does not expose future realized arrivals, passenger identities or the evaluator ledger.

[`dispatch.decide(config, view, policy)`](../../src/gnn_transit/dispatch.py#L53) and replacement decision rules receive the validated `View` and return `(hold_seconds, estimated_net_savings_seconds)`. Policies are `timetable`, `headway` and `transfer-aware`. The transfer-aware rule falls back to timetable without a fresh message. For a fresh one, it compares each longer hold against timetable using the integer ETA error window and seats left after through load and the current queue. Actual boarding also depends on the realized arrival and available seats.

Use `experiment.run` for user-supplied worlds. It checks vehicle IDs and transfer chronology before the first dispatch callback. The independent scorer repeats these checks from the evaluator records. Vehicle IDs must be unique nonempty strings. Vehicle arrivals and transfer readiness must be integer seconds within the horizon. A transfer must name a feeder in the same world and be ready at or after its arrival. The [primary](../../studies/primary/protocol.json) and [second](../../studies/second/protocol.json) studies pin the [registered engine](../../src/gnn_transit/transfers.py#L53). Calling `transfers.run` directly skips the wrapper's checks.

Generated transfers become ready at feeder arrival plus `walk_seconds`. At departure, [`transfers.board(queue, time, seats)`](../../src/gnn_transit/transfers.py#L11) returns a tuple of riders from the supplied route queue, ordered by `(ready, id)` and limited to the available seats after through riders. It rejects negative time or seats. Riders ready exactly at departure qualify. A rider ready a second later cannot board that departure.

## Ledger and independent scoring

[`transfers.score(config, passengers, vehicles, departures, assigned)`](../../src/gnn_transit/transfers.py#L17) takes vehicle-ID-to-departure and rider-ID-to-vehicle mappings. Its `passengers` ledger maps each rider ID to `vehicle`, `completed_at`, `wait_seconds`, `missed_connection` and `unresolved`. It rejects duplicate rider IDs, negative waits and completions past the horizon. Unresolved waits stop at the horizon. The unresolved penalty is separate from `total_passenger_seconds`. A planned transfer counts as missed if the rider boards a later bus or stays unresolved. Totals also report completion counts, missed transfers, 95th-percentile wait and onboard hold time in passenger-seconds.

[`replay_score(record, public, evaluator)`](../../tests/independent_scorer.py#L13) takes the decoded fixture dictionary and the paired records. Without importing the simulator, it reconstructs dispatch views, FIFO assignments, costs and the ledger, then returns the reconstructed score. It raises `ValueError` for inconsistencies it explicitly checks, such as events out of order or mismatched costs. It assumes the expected record structure. An unrecognized event kind or missing key can raise `KeyError`. It checks event times, phases and the hold menu. It does not certify within-phase vehicle order, every route label, the policy name, estimated savings or hold optimality. The [file-based experiment](../../experiment.py#L113) adds trace digests, which the [scorer CLI](../../tests/independent_scorer.py#L132) verifies separately.

## In-memory example

From the repository root, pass this snippet to `PYTHONPATH=src python3.14 -B -` (or use `python3.15`). It uses only the standard library, reads the synthetic fixture and writes no files.

```python
import json
from pathlib import Path
from runpy import run_path

from experiment import run
from gnn_transit.events import generate, load_config

record = json.loads(Path("fixtures/small.json").read_text(encoding="utf-8"))
config = load_config(record)
public, evaluator = run(config, generate(config, 17), "transfer-aware")
replay_score = run_path("tests/independent_scorer.py")["replay_score"]
ledger = replay_score(record, public, evaluator)
assert ledger["total_passenger_seconds"] == public["costs"]["total_passenger_seconds"] == 30229
print(f"{ledger['total_passenger_seconds']} passenger-seconds")
```

The example prints `30229 passenger-seconds`. This matches the public sum of queue and onboard delays before any unresolved penalty.
