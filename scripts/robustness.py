"""Re-score matched transit worlds under alternate unresolved-journey penalties."""

import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PENALTIES = (0, 600, 900, 1200)


def summarize(rows):
    accrued = sum(row["accrued_delta"] for row in rows)
    unresolved = sum(row["unresolved_delta"] for row in rows)
    crossing = Fraction(-accrued, unresolved) if unresolved else None
    return {
        "world_count": len(rows),
        "accrued_delta_sum": accrued,
        "unresolved_delta_sum": unresolved,
        "finite_nonnegative_tie_seconds": str(crossing) if crossing is not None and crossing >= 0 else None,
        "sweep": [
            {
                "penalty_seconds": penalty,
                "mean_score_delta_passenger_seconds": round(
                    (accrued + penalty * unresolved) / len(rows), 6
                ),
                "transfer_aware_wins": sum(
                    row["accrued_delta"] + penalty * row["unresolved_delta"] < 0 for row in rows
                ),
                "headway_wins": sum(
                    row["accrued_delta"] + penalty * row["unresolved_delta"] > 0 for row in rows
                ),
                "ties": sum(
                    row["accrued_delta"] + penalty * row["unresolved_delta"] == 0 for row in rows
                ),
            }
            for penalty in PENALTIES
        ],
    }


def build():
    pilot = json.loads((ROOT / "evidence" / "pilot.json").read_bytes())
    rows = []
    for world in pilot["worlds"]:
        policies = world["policies"]
        scores = {
            policy: {
                "accrued_passenger_seconds": policies[policy]["total_passenger_seconds"],
                "unresolved": policies[policy]["unresolved_count"],
            }
            for policy in ("transfer-aware", "headway")
        }
        aware, headway = scores["transfer-aware"], scores["headway"]
        rows.append({
            "seed": world["seed"],
            "policy_inputs": scores,
            "accrued_delta": aware["accrued_passenger_seconds"] - headway["accrued_passenger_seconds"],
            "unresolved_delta": aware["unresolved"] - headway["unresolved"],
        })
    overall = summarize(rows)
    leave_one_out = [
        {"omitted_seed": row["seed"], **summarize([other for other in rows if other != row])}
        for row in rows
    ]
    crossings = [Fraction(row["finite_nonnegative_tie_seconds"]) for row in leave_one_out
                 if row["finite_nonnegative_tie_seconds"] is not None]
    crossing = Fraction(overall["finite_nonnegative_tie_seconds"])
    return {
        "question": "How sensitive is the transfer-aware versus headway ranking to the unfinished-journey penalty?",
        "finding": (
            f"The mean ranking reverses at {float(crossing):.1f} seconds per unresolved rider. "
            f"Omitting one world moves that cutoff from {float(min(crossings)):.1f} "
            f"to {float(max(crossings)):.1f} seconds."
        ),
        "limitation": "The sweep re-scores ten fixed synthetic worlds and evaluates no changes in dispatch decisions.",
        "source": "evidence/pilot.json",
        "pair_direction": "transfer-aware minus headway",
        "worlds": rows,
        "overall": overall,
        "leave_one_world_out": leave_one_out,
        "leave_one_out_tie_seconds_range": [str(min(crossings)), str(max(crossings))],
        "panel": {
            "title": "Unresolved penalty and mean delay",
            "unit": "mean delta passenger-seconds",
            "labels": [f"{penalty} s penalty" for penalty in PENALTIES],
            "values": [row["mean_score_delta_passenger_seconds"] for row in overall["sweep"]],
            "caption": "Negative differences favor transfer-aware dispatch and positive differences favor headway dispatch.",
        },
    }


def recompute() -> bytes:
    """Recompute the follow-up without changing the saved evidence."""
    result = build()
    return (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "evidence/robustness.json"
    target.write_bytes(recompute())
