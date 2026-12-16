"""Stress reported arrival times with an unannounced common bias or total blackout."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from dataclasses import replace
from statistics import mean
from gnn_transit.events import World, generate, load_config
from gnn_transit.transfers import run

sys.path.insert(0, str(ROOT / "tests"))
from independent_scorer import replay_score

BIASES = (-30, -15, 0, 15, 30, None)


def perturb(world: World, bias: int | None) -> World:
    if bias is not None and type(bias) is not int:
        raise TypeError("Integer seconds or None for blackout")
    messages = () if bias is None else tuple(
        replace(m, eta_ready=m.eta_ready + bias) for m in world.messages
    )
    return replace(world, messages=messages)


def build():
    record = json.loads((ROOT / "fixtures/small.json").read_bytes())
    config = load_config(record)
    rows = []
    for seed in range(10):
        world = generate(config, seed)
        row = {"seed": seed}
        for bias in BIASES:
            public, hidden = run(config, perturb(world, bias), "transfer-aware")
            score = replay_score(record, public, hidden)
            row["blackout" if bias is None else str(bias)] = {
                "delay": score["total_passenger_seconds"], "open": score["unresolved_count"],
                "missed": score["missed_transfers"],
                "holds": {e["pre_action"]["vehicle"]: e["hold_seconds"]
                          for e in public["events"] if e["kind"] == "decide"},
            }
        rows.append(row)
    summaries = {}
    for key in rows[0]:
        if key == "seed":
            continue
        summaries[key] = {
            "mean_minutes": round(mean(r[key]["delay"] for r in rows) / 60, 1),
            "mean_open": mean(r[key]["open"] for r in rows),
            "mean_missed": mean(r[key]["missed"] for r in rows),
            "changes": sum(h != r["0"]["holds"][bus] for r in rows for bus, h in r[key]["holds"].items()),
            "worlds_worse": sum(r[key]["delay"] > r["0"]["delay"] for r in rows),
        }
    return {
        "question": "How does an unannounced shift in feeder estimates change dispatch decisions and passenger delay?",
        "finding": (f"Mean delay was {summaries['0']['mean_minutes']} passenger-minutes at nominal timing, "
                    f"{summaries['-30']['mean_minutes']} with forecasts 30 seconds earlier and "
                    f"{summaries['30']['mean_minutes']} with forecasts 30 seconds later."),
        "limitation": "The same shift affects all messages. Physical arrivals and synthetic demand remain fixed.",
        "rows": rows, "summaries": summaries, "unit": "passenger-seconds per world",
    }

def recompute() -> bytes:
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    (ROOT / "evidence/model-study.json").write_bytes(recompute())
