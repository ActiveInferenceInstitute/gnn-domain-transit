"""Replay an interchange and write paired public and evaluator traces."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from gnn_transit import dispatch, events, transfers
from gnn_transit.dispatch import POLICIES  # noqa: E402
from gnn_transit.events import Config, generate, load_config  # noqa: E402


def encode(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read_json(raw: bytes) -> dict:
    def unique(pairs: list[tuple[str, object]]) -> dict:
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate key {key}")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def digest(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def verify_binding(config: Config, binding: dict, source: bytes) -> str:
    model_hash = digest(source)
    if binding["source_sha256"] != model_hash:
        raise ValueError("Domain model digest mismatch")
    axes = {"routes": len(config.routes), "vehicles_per_route": config.vehicles_per_route,
            "stops": 1, "holds": len(config.holds_seconds)}
    if (binding["schema"] != "gnn-transit/model-binding-v1" or binding["config_schema"] != config.schema
            or binding["axes"] != axes):
        raise ValueError("Domain configuration axes mismatch")
    if binding["clock"] != {"unit": "second", "horizon": config.horizon_seconds, "rule": "transfers.run"}:
        raise ValueError("Domain clock mismatch")
    if binding["holds_seconds"] != list(config.holds_seconds):
        raise ValueError("Domain hold menu mismatch")
    if binding["decisions"] != {"policies": list(POLICIES), "rule": "dispatch.decide"}:
        raise ValueError("Domain decision mismatch")
    expected_priors = {
        "arrival_jitter": "events.Config.arrival_jitter_seconds",
        "ride_jitter": "events.Config.ride_jitter_seconds",
        "onward_ride": "events.Route.ride_seconds",
        "transfer": "events.Route.transfer_probability",
        "local_wave": "events.Route.local_wave",
        "eta_error": "events.Config.eta_error_seconds",
        "world_generator": "events.generate",
    }
    if binding["priors"] != expected_priors:
        raise ValueError("Domain prior mismatch")
    state = source.decode().partition("## StateSpaceBlock\n")[2].partition("## Connections\n")[0]
    if {line.partition("[")[0] for line in state.splitlines() if "[" in line} != set(binding["factors"]):
        raise ValueError("Domain factor mismatch")
    modules = {"events": events, "dispatch": dispatch, "transfers": transfers}
    for names in binding["factors"].values():
        if not isinstance(names, list) or not names:
            raise ValueError("Missing domain factor adapter")
        for name in names:
            module, *components = name.split(".")
            adapter = modules.get(module)
            for component in components:
                adapter = getattr(adapter, component, None)
            if adapter is None or not components:
                raise ValueError(f"Unknown domain adapter {name}")
    return model_hash


def revision() -> dict:
    try:
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, stderr=subprocess.DEVNULL)
        dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        return {"git_revision": None, "git_dirty": None}
    return {"git_revision": head.decode().strip(), "git_dirty": bool(dirty)}


def run(
    config: Config, world: events.World, policy: str, *, decision_rule=dispatch.decide
) -> tuple[dict, dict]:
    """Check transfer feasibility before invoking the registered interchange engine."""
    arrivals = {}
    for vehicle in world.vehicles:
        if not isinstance(vehicle.id, str) or not vehicle.id or vehicle.id in arrivals:
            raise ValueError("Vehicle IDs must be unique nonempty strings")
        if type(vehicle.arrival) is not int or not 0 <= vehicle.arrival <= config.horizon_seconds:
            raise ValueError("Invalid vehicle arrival second")
        arrivals[vehicle.id] = vehicle.arrival
    for person in world.passengers:
        if person.kind != "transfer":
            continue
        feeder = person.from_vehicle
        if not isinstance(feeder, str) or feeder not in arrivals:
            raise ValueError(f"Transfer {person.id} has no arriving feeder")
        if type(person.ready) is not int or not 0 <= person.ready <= config.horizon_seconds:
            raise ValueError(f"Transfer {person.id} has an invalid ready second")
        if person.ready < arrivals[feeder]:
            raise ValueError(f"Transfer {person.id} is ready before feeder arrival")
    return transfers.run(config, world, policy, decision_rule=decision_rule)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--seed", required=True, type=int)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--policy", choices=POLICIES, default="transfer-aware")
    args = parser.parse_args()
    raw = args.config.read_bytes()
    config = load_config(read_json(raw))
    binding = read_json((ROOT / "models/transfer-holds.binding.json").read_bytes())
    source = verify_binding(config, binding, (ROOT / "models/transfer-holds.gnn.md").read_bytes())
    public, evaluator = run(config, generate(config, args.seed), args.policy)
    public.update(config_sha256=digest(raw), source_sha256=source, seed=args.seed, execution=revision())
    public_bytes = encode(public)
    evaluator["public_sha256"] = digest(public_bytes)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.with_suffix(".evaluator.json").write_bytes(encode(evaluator))
    args.output.write_bytes(public_bytes)
    print(f"{args.policy}: {evaluator['score']['passenger_count']} passengers, "
          f"{evaluator['score']['total_passenger_seconds']} passenger-seconds")


if __name__ == "__main__":
    main()
