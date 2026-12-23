"""Generate the graphical abstract, plates, figures, registry and config from evidence JSON.

All plotted values, annotations and sample sizes are read from committed evidence
files at generation time. Outputs are deterministic RGB PNGs on white backgrounds.
"""

from __future__ import annotations

import json
import math
import shutil
import textwrap
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/manuscript"
FIG = PAPER / "figures"

INK = "#0D2542"
MUTED = "#465D70"
RULE = "#C9D6DE"
SOFT = "#EEF4F6"
TEAL = "#00617B"
AQUA = "#3E9BB0"
RUST = "#B34021"
AMBER = "#B86B14"
SLATE = "#5C6F82"
GREEN = "#007A6E"

POLICY = {
    "Timetable": (SLATE, "o"),
    "Headway": (AMBER, "s"),
    "Transfer-aware": (TEAL, "D"),
    "nominal hold": (SLATE, "o"),
    "forecast hold": (TEAL, "D"),
    "nominal successor": (AQUA, "^"),
    "headway": (AMBER, "s"),
}


def load(name: str):
    return json.loads((ROOT / name).read_text())


def style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.edgecolor": RULE,
            "axes.facecolor": "white",
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
        }
    )


def fmt(v: float, digits: int = 2, comma: bool = False) -> str:
    if comma:
        s = f"{v:,.{digits}f}"
    else:
        s = f"{v:.{digits}f}"
    if s.startswith("-") and float(s.replace(",", "")) == 0:
        s = s[1:]
    return s.replace("-", "−")


def signed(v: float, digits: int = 2, comma: bool = False) -> str:
    s = fmt(v, digits, comma)
    return ("+" + s) if v > 0 else s


def save_rgb(fig, filename: str, dpi: int = 200) -> Path:
    path = FIG / filename
    fig.savefig(path, dpi=dpi, facecolor="white")
    plt.close(fig)
    with Image.open(path) as im:
        rgb = im.convert("RGB")
    rgb.save(path, optimize=True)
    with Image.open(path) as check:
        assert check.mode == "RGB" and check.getpixel((0, 0)) == (255, 255, 255)
    return path


def wrap(text: str, width: int) -> list[str]:
    return textwrap.wrap(text, width=width, break_long_words=False)


def draw_arrow(ax, x1, y1, x2, y2, color=INK, lw=1.4, style="-|>", ls="-"):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle=style,
            mutation_scale=11,
            color=color,
            lw=lw,
            linestyle=ls,
            shrinkA=0,
            shrinkB=0,
        )
    )


# ---------------------------------------------------------------------------
# Cover graphical abstract


def cover(record, edition, public, robust, pilot, extension) -> None:
    style()
    fig = plt.figure(figsize=(10.0, 6.5), dpi=200, facecolor="white")
    fig.add_artist(
        Line2D([0.036, 0.964], [0.962, 0.962], color=TEAL, lw=1.4, transform=fig.transFigure)
    )
    fig.text(0.036, 0.930, "GNN    /    " + edition["series"].upper(), color=TEAL, size=9.2, weight="bold")
    fig.text(
        0.964,
        0.930,
        "PAPER " + edition["id"] + "   ·   " + record["version"],
        color=MUTED,
        size=8.4,
        ha="right",
        family="DejaVu Sans Mono",
    )
    fig.text(0.036, 0.852, record["heading"], color=INK, size=22.5, weight="bold")
    fig.text(
        0.036,
        0.792,
        "Two paired synthetic studies: transfer protection at an interchange and headway regulation on a corridor",
        color=MUTED,
        size=10.2,
    )

    # ---- left: mechanism schematic -------------------------------------
    ax = fig.add_axes([0.032, 0.135, 0.475, 0.625])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    for y0, title in ((53, "1   Transfer protection at an interchange"), (2, "2   Headway regulation on a corridor")):
        ax.add_patch(
            FancyBboxPatch(
                (1, y0),
                98,
                43,
                boxstyle="round,pad=0.4,rounding_size=2.5",
                facecolor="white",
                edgecolor=RULE,
                lw=1.0,
            )
        )
        ax.text(4, y0 + 38.2, title, color=TEAL, size=8.3, weight="bold")

    # transfer schematic: routes and buses
    y_route = 79.0
    ax.plot([8, 78], [y_route, y_route], color=INK, lw=1.5, solid_capstyle="round")
    ax.plot([24, 24], [58, 90], color=SLATE, lw=1.2, ls="--")
    for x, name, face in ((19, "A-1", TEAL), (52, "A-2", "white")):
        ax.add_patch(
            FancyBboxPatch(
                (x - 5, y_route - 2.4),
                10,
                4.8,
                boxstyle="round,pad=0.2,rounding_size=1.1",
                facecolor=face,
                edgecolor=TEAL if face == "white" else face,
                lw=1.2,
                zorder=4,
            )
        )
        ax.text(
            x,
            y_route,
            name,
            color="white" if face != "white" else INK,
            size=6.6,
            ha="center",
            va="center",
            weight="bold",
            zorder=5,
        )
    ax.add_patch(
        FancyBboxPatch(
            (9.5, 59.5),
            11,
            4.8,
            boxstyle="round,pad=0.2,rounding_size=1.1",
            facecolor=SLATE,
            edgecolor=SLATE,
            lw=1.2,
            zorder=4,
        )
    )
    ax.text(15, 61.9, "B-1", color="white", size=6.6, ha="center", va="center", weight="bold", zorder=5)
    # hold marker under A-1
    ax.annotate("", xy=(25.5, 74.7), xytext=(19, 74.7), arrowprops=dict(arrowstyle="<->", color=RUST, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text(22.2, 72.0, "hold 60 s", color=RUST, size=6.4, ha="center", weight="bold")

    riders = pilot["separate_replay"]["first_bus_comparison"]["affected_riders"]
    caught = len(riders["transfer"])
    held = len(riders["through"]) + len(riders["local"])
    saved_each = riders["transfer"][0]["timetable_wait"] - riders["transfer"][0]["transfer_aware_wait"]
    hold_seconds = riders["through"][0]["transfer_aware_wait"] - riders["through"][0]["timetable_wait"]
    net = caught * saved_each - held * hold_seconds
    # transfer passengers: three dots moving from feeder to held bus
    for j in range(caught):
        ax.add_patch(Circle((29.0 + 2.1 * j, 66.0 + 0.4 * j), 0.85, facecolor=TEAL, edgecolor="white", lw=0.5, zorder=5))
    draw_arrow(ax, 35.5, 67.8, 27.0, 76.0, color=TEAL, lw=1.1)
    ax.text(37.0, 66.2, f"{caught} caught  ·  +{caught * saved_each:,} p-s saved", color=TEAL, size=6.8, va="center")
    # incumbents dots near held bus
    for j in range(min(held, 15)):
        ax.add_patch(Circle((48.0 + 1.15 * (j % 5), 83.6 + 1.5 * (j // 5)), 0.42, facecolor=SLATE, edgecolor="none"))
    ax.text(56.0, 88.0, f"{held} incumbents  ·  −{held * hold_seconds:,} p-s cost", color=SLATE, size=6.8, va="center")
    ax.text(4, 56.2, f"Seed-17 example: {caught} × {saved_each} s − {held} × {hold_seconds} s = net {net:,} p-s saved", color=INK, size=6.4)

    # corridor schematic: uneven vs regulated spacing
    for row, positions, color, label in (
        (31.5, [11, 27, 35, 64], SLATE, "uneven gaps  →  bunching"),
        (13.0, [11, 30, 49, 68], TEAL, "headway holding  →  regular spacing, onboard cost"),
    ):
        ax.plot([8, 80], [row, row], color=INK if row > 20 else RULE, lw=1.0, zorder=1)
        for x in positions:
            ax.add_patch(
                FancyBboxPatch(
                    (x - 3.4, row - 2.0),
                    6.8,
                    4.0,
                    boxstyle="round,pad=0.2,rounding_size=0.9",
                    facecolor=color,
                    edgecolor=color,
                    lw=1.0,
                    zorder=3,
                )
            )
        ax.text(6.5, row + 5.5, label, color=color, size=6.8, weight="bold")
    draw_arrow(ax, 88.5, 28.0, 88.5, 16.5, color=TEAL, lw=1.1)
    ax.text(91.5, 22.3, "policy", color=TEAL, size=6.2, rotation=90, va="center", ha="center")
    stress2 = public["studies"]["second"]["phases"]["stress"]
    ax.text(
        4,
        5.4,
        f"Stress: gap deviation {signed(stress2['recovery'][0], 1)} s  ·  passenger time {signed(stress2['gain'][0], 0, True)} p-s per corridor",
        color=INK,
        size=6.3,
    )

    # ---- right: headline evidence cards --------------------------------
    ar = fig.add_axes([0.522, 0.135, 0.445, 0.625])
    ar.set_xlim(0, 100)
    ar.set_ylim(0, 100)
    ar.axis("off")

    p = public["studies"]["primary"]
    s = public["studies"]["second"]
    p_stress = p["phases"]["stress"]
    s_stress = s["phases"]["stress"]
    p_rest = p["phases"]["restored"]
    p_mech = p["phases"]["mechanism"]
    tie = float(Fraction(robust["overall"]["finite_nonnegative_tie_seconds"]))
    lo = min(float(Fraction(row["finite_nonnegative_tie_seconds"])) for row in robust["leave_one_world_out"])
    hi = max(float(Fraction(row["finite_nonnegative_tie_seconds"])) for row in robust["leave_one_world_out"])
    n_pro = p_stress["n"]
    n_dev = len(robust["worlds"])

    cards = [
        {
            "xy": (0, 52),
            "accent": TEAL,
            "eyebrow": "TRANSFER PROTECTION  ·  STRESS",
            "value": signed(p_stress["gain"][0], 2),
            "unit": "passenger-seconds saved per interchange",
            "lines": [
                f"paired SE {fmt(p_stress['gain'][1], 2)}  ·  n = {n_pro} paired worlds",
                f"{p_stress['wins']} wins  ·  {p_stress['ties']} ties  ·  {p_stress['losses']} loss",
            ],
        },
        {
            "xy": (51, 52),
            "accent": RUST,
            "eyebrow": "HEADWAY REGULATION  ·  STRESS",
            "value": signed(s_stress["gain"][0], 0, True),
            "unit": "passenger-seconds per corridor (proposal − baseline)",
            "lines": [
                f"paired SE {fmt(s_stress['gain'][1], 1)}  ·  n = {n_pro} paired worlds",
                f"{s_stress['wins']} wins  ·  {s_stress['losses']} losses",
                f"gap deviation {signed(s_stress['recovery'][0], 1)} s (SE {fmt(s_stress['recovery'][1], 1)})",
            ],
        },
        {
            "xy": (0, 2),
            "accent": TEAL,
            "eyebrow": "RESTORE SUCCESSOR CAPACITY",
            "value": signed(p["restoration"][0], 2),
            "unit": "passenger-seconds gain restored − stress",
            "lines": [
                f"paired SE {fmt(p['restoration'][1], 2)}  ·  n = {n_pro} paired worlds",
                f"mechanism {fmt(p_mech['gain'][0], 2)}  →  restored {fmt(p_rest['gain'][0], 2)} p-s",
            ],
        },
        {
            "xy": (51, 2),
            "accent": AMBER,
            "eyebrow": "UNRESOLVED PENALTY BREAK-EVEN",
            "value": f"{tie:,.1f} s",
            "unit": "per unresolved rider  ·  development worlds",
            "lines": [
                f"n = {n_dev} matched worlds  ·  ranking reverses above this penalty",
                f"leave-one-out range {lo:,.1f}–{hi:,.1f} s",
            ],
        },
    ]
    for card in cards:
        x, y = card["xy"]
        ar.add_patch(
            FancyBboxPatch(
                (x, y),
                48,
                44,
                boxstyle="round,pad=0.4,rounding_size=2.5",
                facecolor="white",
                edgecolor=RULE,
                lw=1.0,
            )
        )
        ar.add_patch(Rectangle((x + 0.4, y + 3), 1.1, 38, facecolor=card["accent"], edgecolor="none"))
        ar.text(x + 4.2, y + 38.6, card["eyebrow"], color=card["accent"], size=6.9, weight="bold")
        ar.text(x + 4.2, y + 27.4, card["value"], color=INK, size=20.0, weight="bold")
        unit_lines = wrap(card["unit"], 49)
        uy = y + 21.6
        for unit_line in unit_lines:
            ar.text(x + 4.2, uy, unit_line, color=MUTED, size=6.4)
            uy -= 3.9
        detail_lines = []
        for line in card["lines"]:
            detail_lines.extend(wrap(line, 52) if len(line) > 52 else [line])
        yy = uy - 0.6
        for line in detail_lines:
            ar.text(x + 4.2, yy, line, color=INK, size=6.4)
            yy -= 4.4

    # ---- footer ---------------------------------------------------------
    fig.add_artist(
        Line2D([0.036, 0.964], [0.104, 0.104], color=RULE, lw=0.8, transform=fig.transFigure)
    )
    fig.text(
        0.036,
        0.072,
        "All studies synthetic. Paired SE = Monte Carlo standard error within matched worlds, not field uncertainty. Ties retained in denominators.",
        color=MUTED,
        size=6.8,
    )
    fig.text(
        0.036,
        0.040,
        "Sources: evidence/public-summary.json · evidence/robustness.json · evidence/pilot.json · DOI "
        + record["doi"]
        + " · Graphical abstract",
        color=MUTED,
        size=6.8,
    )
    save_rgb(fig, "cover.png")


# ---------------------------------------------------------------------------
# Frontmatter plates


def plate_shell(k: int, title: str, unit: str, subtitle: str):
    style()
    fig = plt.figure(figsize=(9.0, 7.1), dpi=200, facecolor="white")
    fig.add_artist(Line2D([0.045, 0.955], [0.965, 0.965], color=TEAL, lw=1.6, transform=fig.transFigure))
    fig.text(0.048, 0.935, "TRANSFER PROTECTION  ·  DEVELOPMENT CONTROL", color=TEAL, size=8.0, weight="bold")
    fig.text(0.952, 0.935, f"PLATE {k:02d}  /  04", color=MUTED, size=8.0, ha="right", family="DejaVu Sans Mono")
    fig.text(0.048, 0.872, title, color=INK, size=18.5, weight="bold")
    fig.text(0.048, 0.823, unit, color=TEAL, size=11.0, weight="bold")
    fig.text(0.048, 0.785, subtitle, color=MUTED, size=8.6)
    ax = fig.add_axes([0.145, 0.345, 0.71, 0.385])
    return fig, ax


def plate_finish(fig, takeaway: str, n_worlds: int, riders: int, source: str, k: int) -> None:
    fig.add_artist(Line2D([0.048, 0.952], [0.278, 0.278], color=RULE, lw=0.9, transform=fig.transFigure))
    fig.text(0.048, 0.246, "TAKEAWAY", color=TEAL, size=7.8, weight="bold")
    lines = wrap(takeaway, 105)[:3]
    for j, line in enumerate(lines):
        fig.text(0.048, 0.207 - j * 0.042, line, color=INK, size=10.0)
    fig.text(
        0.048,
        0.060,
        f"n = {n_worlds} matched synthetic worlds  ·  {riders:,} rider records per policy  ·  same passenger and travel draws",
        color=MUTED,
        size=7.0,
    )
    fig.text(0.048, 0.033, f"Source: {source}  ·  {k} of 4 development-control plates", color=MUTED, size=6.7)
    save_rgb(fig, f"panel-{k}.png")


def plates(pilot, edition, robust) -> list[tuple[str, str, str, str]]:
    panels = pilot["panels"]
    worlds = pilot["worlds"]
    policy_order = ["Timetable", "Headway", "Transfer-aware"]
    key = {"Timetable": "timetable", "Headway": "headway", "Transfer-aware": "transfer-aware"}
    riders = sum(w["policies"]["timetable"]["passenger_count"] for w in worlds)
    n_worlds = len(worlds)
    out = []

    # --- Plate 1: passenger delay (paired world dots + mean markers) ------
    p = panels[0]
    fig, ax = plate_shell(
        1,
        p["title"],
        p["unit"] + " per world  (lower is better)",
        "Each small marker is one matched world; large markers mark policy means.",
    )
    vals = {name: [w["policies"][key[name]]["total_passenger_seconds"] / 60.0 for w in worlds] for name in policy_order}
    means = p["values"]
    order = ["Timetable", "Headway", "Transfer-aware"]
    for i, name in enumerate(order):
        y = 2 - i
        color, marker = POLICY[name]
        v = vals[name]
        jitter = [((j % 5) - 2) * 0.075 for j in range(len(v))]
        ax.scatter(v, [y + dj for dj in jitter], s=18, facecolors="white", edgecolors=color, linewidths=1.0, zorder=3)
        ax.scatter([means[i]], [y], s=125, marker=marker, color=color, edgecolors="white", linewidths=1.0, zorder=5)
        ax.text(means[i] + 13, y + 0.27, fmt(means[i], 2), color=color, size=9.2, weight="bold", va="bottom")
    ax.set_yticks([2, 1, 0], order)
    ax.set_ylim(-0.6, 2.65)
    ax.set_xlim(220, 860)
    ax.set_xticks([250, 400, 550, 700, 850])
    ax.grid(axis="x", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=9.5, pad=6)
    ax.set_xlabel("passenger-minutes per world (axis starts at 220)", fontsize=9.0, labelpad=7)
    deltas = pilot["paired_transfer_aware_minus_baseline"]
    ta_tt = sum(r["delta_passenger_seconds"] / 60 for r in deltas["timetable"]) / n_worlds
    ta_hw = sum(r["delta_passenger_seconds"] / 60 for r in deltas["headway"]) / n_worlds
    ax.text(
        0.01,
        0.98,
        f"transfer-aware minus timetable: {signed(ta_tt, 1)} p-min  ·  minus headway: {signed(ta_hw, 1)} p-min",
        transform=ax.transAxes,
        color=INK,
        fontsize=8.2,
        va="top",
    )
    takeaway = (
        "Queueing until boarding or closing plus onboard hold time. Transfer-aware dispatch averages "
        f"{abs(ta_tt):.1f} fewer passenger-minutes than timetable dispatch and {abs(ta_hw):.1f} fewer than headway dispatch across ten matched worlds."
    )
    plate_finish(fig, takeaway, n_worlds, riders, "evidence/pilot.json", 1)
    out.append(("00a_plate.md", p["title"], p["caption"], "fig:panel1"))

    # --- Plate 2: missed planned connections ------------------------------
    p = panels[1]
    fig, ax = plate_shell(
        2,
        p["title"],
        p["unit"] + " per world  (lower is better)",
        "Each small circle is one matched world; large markers mark policy means.",
    )
    vals = {name: [w["policies"][key[name]]["missed_transfers"] for w in worlds] for name in policy_order}
    means = p["values"]
    for i, name in enumerate(order):
        y = 2 - i
        color, marker = POLICY[name]
        ax.scatter(vals[name], [y + ((j % 5) - 2) * 0.085 for j in range(n_worlds)], s=18, facecolors="white", edgecolors=color, linewidths=1.0)
        ax.scatter([means[i]], [y], s=125, marker=marker, color=color, edgecolors="white", linewidths=1.0, zorder=5)
        ax.text(means[i] + 0.45, y + 0.24, fmt(means[i], 2), color=color, size=9.2, weight="bold", va="bottom")
    ax.set_yticks([2, 1, 0], order)
    ax.set_ylim(-0.6, 2.65)
    ax.set_xlim(0, 23)
    ax.set_xticks([0, 5, 10, 15, 20])
    ax.grid(axis="x", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=9.5, pad=6)
    ax.set_xlabel("riders per world who missed a planned connection", fontsize=9.0, labelpad=7)
    diff_tt = means[2] - means[0]
    diff_hw = means[2] - means[1]
    ax.text(
        0.01,
        0.98,
        f"headway lowest: {fmt(means[1], 1)}  ·  transfer-aware {fmt(means[2], 1)}  ·  timetable {fmt(means[0], 1)}",
        transform=ax.transAxes,
        color=INK,
        fontsize=8.2,
        va="top",
    )
    takeaway = (
        "Missed planned connections follow the published timetable plus walking. A rider moved to an earlier bus can gain "
        "delay without changing this count; headway dispatch records the fewest misses in the development worlds."
    )
    plate_finish(fig, takeaway, n_worlds, riders, "evidence/pilot.json", 2)
    out.append(("00b_plate.md", p["title"], p["caption"], "fig:panel2"))

    # --- Plate 3: 95th-percentile passenger delay --------------------------
    p = panels[2]
    fig, ax = plate_shell(
        3,
        p["title"],
        p["unit"] + "  (averaged over worlds; lower is better)",
        "Thin lines join each world across policies; large markers mark policy means.",
    )
    vals = {name: [w["policies"][key[name]]["wait95_seconds"] for w in worlds] for name in policy_order}
    for j in range(n_worlds):
        ys = [vals[name][j] for name in policy_order]
        ax.plot([0, 1, 2], ys, color=RULE, lw=0.9, zorder=1)
        for x, y in zip([0, 1, 2], ys):
            ax.scatter([x], [y], s=12, color=MUTED, alpha=0.55, zorder=2)
    for x, name in enumerate(policy_order):
        color, marker = POLICY[name]
        mean = p["values"][x]
        ax.scatter([x], [mean], s=130, marker=marker, color=color, edgecolors="white", linewidths=1.0, zorder=5)
        ax.annotate(
            fmt(mean, 1),
            (x, mean),
            xytext=(-4 if x == 2 else 8, 11),
            textcoords="offset points",
            color=color,
            size=9.4,
            weight="bold",
            ha="center",
            zorder=6,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.2),
        )
    ax.set_xticks([0, 1, 2], policy_order)
    ax.set_xlim(-0.45, 2.45)
    ax.set_ylim(770, 878)
    ax.grid(axis="y", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=9.5, pad=6)
    ax.set_ylabel("seconds", fontsize=9.0)
    spread = max(p["values"]) - min(p["values"])
    takeaway = (
        f"Each world's 95th percentile is computed over all riders, including censored waits, before averaging. Policy means span {spread:.1f} s "
        f"and individual worlds span {min(min(v) for v in vals.values()):.0f}–{max(max(v) for v in vals.values()):.0f} s."
    )
    plate_finish(fig, takeaway, n_worlds, riders, "evidence/pilot.json", 3)
    out.append(("00c_plate.md", p["title"], p["caption"], "fig:panel3"))

    # --- Plate 4: unresolved journeys at closing ---------------------------
    p = panels[3]
    fig, ax = plate_shell(
        4,
        p["title"],
        p["unit"] + " per world  (lower is better)",
        "Lollipops and large markers show policy means; small circles show matched-world counts.",
    )
    vals = {name: [w["policies"][key[name]]["unresolved_count"] for w in worlds] for name in policy_order}
    means = p["values"]
    for i, name in enumerate(order):
        y = 2 - i
        color, marker = POLICY[name]
        ax.hlines(y, 0, means[i], color=color, lw=2.0, alpha=0.8, zorder=2)
        ax.scatter(vals[name], [y + ((j % 5) - 2) * 0.085 for j in range(n_worlds)], s=16, facecolors="white", edgecolors=color, linewidths=0.9, zorder=3)
        ax.scatter([means[i]], [y], s=125, marker=marker, color=color, edgecolors="white", linewidths=1.0, zorder=5)
        ax.text(means[i] + 0.5, y + 0.24, fmt(means[i], 1), color=color, size=9.2, weight="bold", va="bottom")
    ax.set_yticks([2, 1, 0], order)
    ax.set_ylim(-0.6, 2.65)
    ax.set_xlim(0, 31)
    ax.set_xticks([0, 10, 20, 30])
    ax.grid(axis="x", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=9.5, pad=6)
    ax.set_xlabel("riders still queued at closing per world", fontsize=9.0, labelpad=7)
    tie = float(Fraction(robust["overall"]["finite_nonnegative_tie_seconds"]))
    ax.text(
        0.01,
        0.98,
        f"headway lowest: {fmt(means[1], 1)}  ·  transfer-aware {fmt(means[2], 1)}  ·  penalty break-even {fmt(tie, 1)} s per unresolved rider",
        transform=ax.transAxes,
        color=INK,
        fontsize=8.2,
        va="top",
    )
    takeaway = (
        "Every rider still queued at closing remains in the ledger. Headway dispatch leaves the fewest unresolved journeys, "
        f"and the development mean ranking reverses at a {tie:.1f}-second penalty per unresolved rider."
    )
    plate_finish(fig, takeaway, n_worlds, riders, "evidence/pilot.json", 4)
    out.append(("00d_plate.md", p["title"], p["caption"], "fig:panel4"))
    return out


# ---------------------------------------------------------------------------
# In-text panels


def panel5(robust) -> tuple[str, str]:
    style()
    overall = robust["overall"]
    rows = overall["sweep"]
    penalties = [row["penalty_seconds"] for row in rows]
    means = [row["mean_score_delta_passenger_seconds"] for row in rows]
    ses = []
    for pen in penalties:
        vals = [w["accrued_delta"] + pen * w["unresolved_delta"] for w in robust["worlds"]]
        mu = sum(vals) / len(vals)
        ses.append(math.sqrt(sum((v - mu) ** 2 for v in vals) / (len(vals) * (len(vals) - 1))))
    tie = float(Fraction(overall["finite_nonnegative_tie_seconds"]))
    fig = plt.figure(figsize=(9.0, 4.9), dpi=200, facecolor="white")
    fig.add_artist(Line2D([0.045, 0.955], [0.955, 0.955], color=TEAL, lw=1.5, transform=fig.transFigure))
    fig.text(0.048, 0.915, "UNRESOLVED PENALTY AND MEAN DELAY", color=TEAL, size=9.0, weight="bold")
    fig.text(0.952, 0.915, "FOLLOW-UP", color=MUTED, size=8.0, ha="right", family="DejaVu Sans Mono")
    fig.text(0.048, 0.855, "Unresolved penalty and mean delay", color=INK, size=15.5, weight="bold")
    fig.text(
        0.048,
        0.815,
        "mean transfer-aware minus headway difference in passenger-seconds per world  ·  n = 10 matched development worlds",
        color=MUTED,
        size=8.2,
    )
    ax = fig.add_axes([0.11, 0.245, 0.84, 0.53])
    ax.axhline(0, color=INK, lw=1.0)
    ax.axvline(tie, color=AMBER, lw=1.1, ls="--")
    ax.plot(penalties, means, color=TEAL, lw=1.4, alpha=0.75, zorder=1)
    for pen, mean, se, row in zip(penalties, means, ses, rows):
        color = TEAL if mean <= 0 else RUST
        marker = "o" if mean <= 0 else "s"
        ax.errorbar(
            [pen],
            [mean],
            yerr=se,
            fmt=marker,
            color=color,
            ecolor=color,
            elinewidth=1.2,
            capsize=4,
            markersize=8,
            markeredgecolor="white",
            markeredgewidth=0.8,
            zorder=4,
        )
        label_y = mean + se + 160 if mean >= 0 else mean - se - 160
        ax.text(
            pen,
            label_y,
            signed(mean, 1),
            color=color,
            size=9.0,
            ha="center",
            weight="bold",
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0),
        )
    ax.set_xticks(
        penalties,
        [
            f"{p:,.0f}\n{row['transfer_aware_wins']}W · {row['ties']}T · {row['headway_wins']}L"
            for p, row in zip(penalties, rows)
        ],
    )
    ax.set_xlim(-70, 1270)
    ax.set_ylim(-2900, 2750)
    ax.set_xlabel("Extra penalty per unresolved rider (seconds)", fontsize=9.2, labelpad=6)
    ax.set_ylabel("Mean score difference (passenger-seconds)", fontsize=9.2, labelpad=6)
    ax.grid(axis="y", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=8.8, pad=5)
    ax.text(
        tie - 20,
        2620,
        f"break-even {tie:,.1f} s",
        color=AMBER,
        size=8.0,
        ha="right",
        va="top",
        weight="bold",
    )
    fig.text(0.048, 0.105, "Negative favors transfer-aware; positive favors headway. Whiskers: 1 paired SE across 10 worlds; W/T/L tick labels = winners/ties/losers.", color=MUTED, size=7.1)
    save_rgb(fig, "panel-5.png")
    n_worlds = len(robust["worlds"])
    penalty_text = ", ".join(f"{p:,.0f}" for p in penalties[:-1]) + f" and {penalties[-1]:,.0f}"
    value_text = ", ".join(fmt(m, 1) for m in means)
    caption = (
        "Mean transfer-aware minus headway score difference in passenger-seconds per world at four unresolved-journey "
        f"penalties ({penalty_text} seconds), across {n_worlds} matched development worlds. Whiskers show one paired standard "
        f"error, the dashed line marks the {tie:,.1f}-second break-even, and negative values favor transfer-aware dispatch."
    )
    alt = (
        "Point-and-line chart of mean transfer-aware minus headway score difference in passenger-seconds per world at "
        f"{', '.join(f'{p:,.0f}' for p in penalties[:-1])} and {penalties[-1]:,.0f} second unresolved penalties; values "
        f"{value_text} with paired standard errors and break-even {tie:,.1f} seconds; negative favors transfer-aware."
    )
    return caption, alt


def panel6(extension) -> tuple[str, str]:
    style()
    offsets = [0, 300, 600, 1200]
    colors = {"5": TEAL, "20": SLATE}
    markers = {"5": "o", "20": "s"}
    fig = plt.figure(figsize=(9.0, 5.1), dpi=200, facecolor="white")
    fig.add_artist(Line2D([0.045, 0.955], [0.955, 0.955], color=TEAL, lw=1.5, transform=fig.transFigure))
    fig.text(0.048, 0.915, "TERMINAL RECOVERY EXTENSION", color=TEAL, size=9.0, weight="bold")
    fig.text(0.952, 0.915, "CONTRAST", color=MUTED, size=8.0, ha="right", family="DejaVu Sans Mono")
    fig.text(0.048, 0.855, "Passenger delay with recovery departures", color=INK, size=15.5, weight="bold")
    n_worlds = len(extension["rows"])
    fig.text(
        0.048,
        0.815,
        f"transfer-aware minus headway in recovery-adjusted passenger-seconds per world  ·  n = {n_worlds} matched worlds",
        color=MUTED,
        size=8.2,
    )
    ax = fig.add_axes([0.115, 0.20, 0.62, 0.56])
    ax.axhline(0, color=INK, lw=1.0)
    for cap in ("5", "20"):
        means, lows, highs = [], [], []
        for off in offsets:
            rec = extension["recovery"][f"{cap}/{off}"]
            means.append(rec["mean_delta"])
            lows.append(rec["bootstrap_95"][0])
            highs.append(rec["bootstrap_95"][1])
        offset_x = -38 if cap == "5" else 38
        ax.errorbar(
            [off + offset_x for off in offsets],
            means,
            yerr=[[m - l for m, l in zip(means, lows)], [h - m for m, h in zip(means, highs)]],
            fmt=markers[cap],
            color=colors[cap],
            ecolor=colors[cap],
            elinewidth=1.2,
            capsize=4,
            linestyle="-" if cap == "5" else "--",
            linewidth=1.2,
            markersize=7,
            markerfacecolor=colors[cap] if cap == "5" else "white",
            markeredgecolor=colors[cap],
            markeredgewidth=1.3,
            label=f"{cap} seats per route",
            zorder=4,
        )
        if cap == "5":
            for off, mean in zip(offsets, means):
                ax.annotate(
                    signed(mean, 1),
                    (off + offset_x, mean),
                    xytext=(4, 14),
                    textcoords="offset points",
                    color=colors[cap],
                    size=8.4,
                    ha="left",
                    weight="bold",
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.0),
                    zorder=6,
                )
    ax.set_xticks(offsets, [f"+{o:,} s" for o in offsets])
    ax.set_xlim(-100, 1300)
    ax.set_ylim(-1850, 520)
    ax.set_xlabel("First recovery departure after service cutoff", fontsize=9.2, labelpad=6)
    ax.set_ylabel("Difference (passenger-seconds per world)", fontsize=9.2, labelpad=6)
    ax.grid(axis="y", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=8.8, pad=5)
    ax.legend(loc="upper left", frameon=False, fontsize=7.8, ncol=2, handletextpad=0.5, columnspacing=1.2)
    ax.text(1230, -150, "negative favors transfer-aware", color=MUTED, size=7.6, ha="right")
    wins = [extension["recovery"][f"5/{off}"]["transfer_aware_wins"] for off in offsets]
    ax.text(
        0.01,
        0.03,
        "five-seat wins: " + ", ".join(f"{w}/{n_worlds}" for w in wins) + "  ·  error bars: 95% paired bootstrap intervals",
        transform=ax.transAxes,
        color=MUTED,
        size=7.3,
    )
    fig.text(
        0.048,
        0.085,
        "Each route has five or twenty seats every 600 seconds; the twenty-seat fleet clears each terminal queue in one departure in this sample.",
        color=MUTED,
        size=7.4,
    )
    save_rgb(fig, "panel-6.png")
    offset_text = ", ".join(f"{o:,}" for o in offsets[:-1]) + f" and {offsets[-1]:,}"
    five = [extension["recovery"][f"5/{off}"]["mean_delta"] for off in offsets]
    twenty = [extension["recovery"][f"20/{off}"]["mean_delta"] for off in offsets]
    caption = (
        "Mean transfer-aware minus headway difference in recovery-adjusted passenger-seconds per world across "
        f"{n_worlds} matched worlds for five-seat (filled markers) and twenty-seat (open markers) recovery fleets every 600 seconds, at first "
        f"departure offsets of {offset_text} seconds. Whiskers are 95% paired bootstrap intervals; negative values "
        "favor transfer-aware dispatch."
    )
    alt = (
        f"Recovery-adjusted paired difference plot across {n_worlds} matched worlds. Five-seat means {fmt(five[0], 2)} at +0 s, "
        f"{fmt(five[1], 2)} at +300 s, {fmt(five[2], 2)} at +600 s, {fmt(five[3], 2)} at +1200 s with 95% bootstrap intervals; "
        f"twenty-seat means {fmt(twenty[0], 1)}, {fmt(twenty[1], 1)}, {fmt(twenty[2], 1)}, {fmt(twenty[3], 1)}. "
        "Negative favors transfer-aware."
    )
    return caption, alt


def panel7(generative) -> tuple[str, str]:
    style()
    held = generative["phases"]["heldout"]
    spec = generative["spec"]
    names = [spec["baseline"], spec["proposal"]]
    names.extend(name for name in held["scores"] if name not in names)
    labels = [name.replace("_", " ") for name in names]
    values = [held["scores"][key]["mean"] for key in names]
    contrast = held["contrast"]
    fig = plt.figure(figsize=(9.0, 5.0), dpi=200, facecolor="white")
    fig.add_artist(Line2D([0.045, 0.955], [0.955, 0.955], color=TEAL, lw=1.5, transform=fig.transFigure))
    fig.text(0.048, 0.915, "HELD-OUT FORECAST COMPARISON", color=TEAL, size=9.0, weight="bold")
    fig.text(0.952, 0.915, "HELD OUT", color=MUTED, size=8.0, ha="right", family="DejaVu Sans Mono")
    fig.text(0.048, 0.855, "Held-out performance", color=INK, size=15.5, weight="bold")
    fig.text(
        0.048,
        0.815,
        f"mean accrued passenger-seconds per world across {held['n']} held-out worlds  ·  lower is better  ·  4 arms share the same draws",
        color=MUTED,
        size=8.2,
    )
    ax = fig.add_axes([0.19, 0.19, 0.58, 0.59])
    for i, (label, value) in enumerate(zip(labels, values)):
        y = len(labels) - 1 - i
        color, marker = POLICY.get(label, (SLATE, "o"))
        if label == "nominal successor":
            color, marker = AQUA, "^"
        ax.hlines(y, 29900, value, color=color, lw=1.8, alpha=0.55, zorder=1)
        ax.scatter([value], [y], s=100, marker=marker, color=color, edgecolors="white", linewidths=0.9, zorder=4)
        ax.text(value + 130, y, fmt(value, 1, True), color=color, size=9.0, va="center", weight="bold")
    ax.set_yticks(list(range(len(labels)))[::-1], labels)
    ax.set_ylim(-0.65, len(labels) - 0.35)
    ax.set_xlim(29900, 32250)
    ax.set_xticks([30000, 30500, 31000, 31500, 32000])
    ax.grid(axis="x", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=9.3, pad=6)
    ax.set_xlabel("accrued passenger-seconds per world (axis starts at 29,900)", fontsize=9.0, labelpad=6)
    ax.text(
        0.01,
        0.98,
        f"paired forecast − nominal: {signed(contrast['mean'], 1)} p-s (SE {fmt(contrast['se'], 1)}); "
        f"{contrast['ties']}/{held['n']} ties",
        transform=ax.transAxes,
        color=INK,
        size=8.0,
        va="top",
        bbox=dict(facecolor="white", edgecolor="none", pad=1.5),
        zorder=6,
    )
    fig.text(0.048, 0.085, "First two rows form the preassigned paired contrast; the nominal-successor ablation keeps corrected accounting with a 600-second successor.", color=MUTED, size=7.4)
    save_rgb(fig, "panel-7.png")
    n_worlds = held["n"]
    caption = (
        f"Mean accrued passenger-seconds per world across {n_worlds} held-out worlds for the four forecast-control arms. Lower "
        "values are preferred. The first two rows form the paired comparison, and the nominal-successor ablation isolates "
        "the forecast input from the corrected accounting and count model."
    )
    alt = (
        f"Held-out arm means in accrued passenger-seconds per world across {n_worlds} worlds: nominal hold "
        f"{held['scores']['nominal_hold']['mean']:.0f}, forecast hold {held['scores']['forecast_hold']['mean']:.0f}, "
        f"headway {held['scores']['headway']['mean']:.0f}, nominal successor {held['scores']['nominal_successor']['mean']:.0f}; "
        f"paired forecast minus nominal contrast {signed(contrast['mean'], 1)} with SE {fmt(contrast['se'], 1)}, "
        f"{contrast['ties']} ties; lower is better."
    )
    return caption, alt


def paired_figure(primary_orig, second_orig, validation_orig, validation_second) -> tuple[str, str]:
    style()
    fig = plt.figure(figsize=(9.2, 6.0), dpi=200, facecolor="white")
    axes = fig.subplots(2, 1)
    fig.subplots_adjust(left=0.245, right=0.80, top=0.90, bottom=0.085, hspace=0.62)
    specs = [
        ("A   Transfer protection (passenger-seconds per interchange)", primary_orig, validation_orig),
        ("B   Headway regulation (platform + holding passenger-seconds per corridor)", second_orig, validation_second),
    ]
    for ax, (title, orig, val) in zip(axes, specs):
        orig_summary = [orig["phases"][n]["summary"] for n in ("mechanism", "stress")]
        direction = 1 if json.loads((ROOT / "studies" / ("primary" if "Transfer" in title else "second") / "design.json").read_bytes())["direction"] == "max" else -1
        orig_vals = [direction * s["delta"] for s in orig_summary]
        orig_ses = [s["se"] for s in orig_summary]
        val_vals = [val["phases"][n]["gain"][0] for n in ("mechanism", "stress")]
        val_ses = [val["phases"][n]["gain"][1] for n in ("mechanism", "stress")]
        values = [orig_vals[0], val_vals[0], orig_vals[1], val_vals[1]]
        ses = [orig_ses[0], val_ses[0], orig_ses[1], val_ses[1]]
        bound = max(abs(v) + 2.1 * r for v, r in zip(values, ses)) or 1
        ax.axvline(0, color=INK, lw=1.0)
        ax.set_xlim(-1.12 * bound, 1.12 * bound)
        ax.set_ylim(3.6, -0.6)
        ax.set_yticks(
            range(4),
            [
                "Mechanism · original (n=128)",
                "Mechanism · validation (n=512)",
                "Stress · original (n=128)",
                "Stress · validation (n=512)",
            ],
        )
        ax.tick_params(axis="both", length=0, labelsize=8.6, labelcolor=INK, pad=6)
        ax.ticklabel_format(style="plain", axis="x", useOffset=False)
        ax.locator_params(axis="x", nbins=5)
        ax.set_title(title, loc="left", fontsize=10.4, color=INK, fontweight="bold", pad=9)
        for j, (v, r) in enumerate(zip(values, ses)):
            setting = "mechanism" if j < 2 else "stress"
            color = TEAL if setting == "mechanism" else RUST
            marker = "s" if j % 2 == 0 else "o"
            filled = j % 2 == 0
            ax.errorbar(
                v,
                j,
                xerr=1.96 * r,
                fmt=marker,
                color=color,
                ecolor=color,
                elinewidth=1.3,
                capsize=4,
                markersize=6.4,
                markerfacecolor=color if filled else "white",
                markeredgecolor=color,
                markeredgewidth=1.2,
                zorder=4,
            )
            ax.text(
                1.14 * bound,
                j,
                "+0"
                if v == 0
                else signed(
                    v,
                    0 if abs(v) >= 100 else (1 if abs(v) >= 10 else 2),
                    abs(v) >= 100,
                ),
                color=color,
                va="center",
                ha="left",
                fontsize=9.0,
                clip_on=False,
                weight="bold" if setting == "stress" else "normal",
            )
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", lw=0.5, color=RULE)
    fig.text(
        0.5,
        0.022,
        "Positive values favor the proposed rule after orienting each outcome. Whiskers: 95% CI (1.96 paired SE); squares original n=128, circles validation n=512.",
        ha="center",
        color=MUTED,
        size=7.4,
    )
    save_rgb(fig, "paired.png")

    def study_values(orig, validation, key):
        direction = (
            1
            if json.loads(
                (ROOT / "studies" / key / "design.json").read_bytes()
            )["direction"]
            == "max"
            else -1
        )
        original = [
            direction * orig["phases"][name]["summary"]["delta"]
            for name in ("mechanism", "stress")
        ]
        replicated = [
            validation["phases"][name]["gain"][0]
            for name in ("mechanism", "stress")
        ]
        return original, replicated

    p_orig, p_val = study_values(primary_orig, validation_orig, "primary")
    s_orig, s_val = study_values(second_orig, validation_second, "second")

    def effect_text(value):
        return signed(
            value,
            0 if abs(value) >= 100 else (1 if abs(value) >= 10 else 2),
            abs(value) >= 100,
        )

    caption = (
        "Original and independently generated paired estimates for both studies. Squares show the original 128-pair "
        "estimates and circles the 512-pair independent-validation estimates; whiskers extend 1.96 paired standard errors either "
        "side of each mean. Positive values favor the proposed policy after orienting each outcome, and panels use separate "
        "scales and units."
    )
    alt = (
        "Two-panel forest plot of original 128-pair and independent-validation 512-pair estimates. Study I transfer protection: "
        f"original mechanism {effect_text(p_orig[0])}, validation {effect_text(p_val[0])}, "
        f"original stress {effect_text(p_orig[1])}, validation {effect_text(p_val[1])} passenger-seconds per interchange. "
        "Study II headway regulation: "
        f"original mechanism {effect_text(s_orig[0])}, validation {effect_text(s_val[0])}, "
        f"original stress {effect_text(s_orig[1])}, validation {effect_text(s_val[1])} passenger-seconds per corridor. "
        "Positive favors the proposed rule."
    )
    return caption, alt


# ---------------------------------------------------------------------------
# New evidence figures


def design_figure(pilot, robustness, extension, generative, public, validation, domain_check) -> tuple[str, str]:
    style()
    fig = plt.figure(figsize=(10.0, 6.4), dpi=200, facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.add_artist(Line2D([0.035, 0.965], [0.978, 0.978], color=TEAL, lw=1.4, transform=fig.transFigure))
    ax.text(3.4, 95.0, "EVIDENCE ARCHITECTURE  ·  TWO PAIRED STUDIES", color=TEAL, size=8.4, weight="bold")
    ax.text(3.4, 89.6, "Two paired studies, four separate evidence layers", color=INK, size=17.0, weight="bold")
    ax.text(
        3.4,
        85.6,
        "Each world pair shares exogenous passenger and travel draws; policies differ only in admissible information and action rule. Units are never pooled across studies.",
        color=MUTED,
        size=7.8,
    )
    primary = load("evidence/primary.json")
    second = load("evidence/second.json")
    pilot_worlds = len(pilot["worlds"])
    riders = sum(w["policies"]["timetable"]["passenger_count"] for w in pilot["worlds"])
    extension_worlds = len(extension["rows"])
    generative_dev = generative["phases"]["development"]["n"]
    generative_held = generative["phases"]["heldout"]["n"]
    cells = domain_check["measures"]["summaries"]["550"]["cells"]
    cadences = len(domain_check["measures"]["summaries"])
    validation_n = validation["primary"]["phases"]["mechanism"]["n"]
    public_n = public["studies"]["primary"]["phases"]["stress"]["n"]

    def pair_counts(study):
        return " · ".join(
            f"{len(study['phases'][name]['rows'])} {name}"
            for name in ("development", "mechanism", "stress")
        )

    layers = [
        (
            68.0,
            "1   Earlier controls and diagnostics",
            [
                f"{pilot_worlds}-world development pilot (Study I, 3 policies, {riders:,} rider records/policy)",
                f"{extension_worlds}-world terminal recovery extension (5/20 seats × 4 offsets, 2,000 bootstraps)",
                f"{generative_dev}/{generative_held}-world forecast control (4 arms; nominal-successor ablation)",
                f"{cells}-cell exact grid × {cadences} realized cadences",
            ],
            SLATE,
        ),
        (
            50.0,
            "2   Original paired studies",
            [
                f"Study I: {pair_counts(primary)} matched pairs  (accrued passenger-seconds per interchange)",
                f"Study II: {pair_counts(second)} matched pairs  (platform + holding passenger-seconds per corridor)",
                "Recovery endpoints: terminal clearance cost (I) · mean absolute gap deviation (II)",
            ],
            TEAL,
        ),
        (
            32.0,
            "3   Independent validation",
            [
                f"{validation_n} fresh labels per study per setting (mechanism, stress)",
                "Second generator, policy implementation and evaluator; rider conservation and waiting-area checks",
                "JAX / RxInfer paired-moment and posterior-predictive checks on the same records",
            ],
            AQUA,
        ),
        (
            12.0,
            "4   Registered prospective protocol (primary inference)",
            [
                f"{public_n} shared labels per study: mechanism, stress (primary), restored-capacity/restored-demand diagnostic",
                "Restoration reuses labels and contributes no extra independent observation; primary estimate = stress mean paired gain",
                f"Exploratory two-factor grids and margins reuse these same {public_n} labels (post hoc, not replication)",
            ],
            RUST,
        ),
    ]
    for y, title, items, accent in layers:
        ax.add_patch(
            FancyBboxPatch(
                (3.2, y),
                93.6,
                13.6,
                boxstyle="round,pad=0.35,rounding_size=1.6",
                facecolor="white",
                edgecolor=RULE,
                lw=1.0,
            )
        )
        ax.add_patch(Rectangle((3.6, y + 1.0), 0.8, 11.6, facecolor=accent, edgecolor="none"))
        ax.text(6.2, y + 10.2, title, color=accent, size=8.2, weight="bold")
        for i, item in enumerate(items):
            ax.text(6.2 + 1.2 * i, y + 7.2 - 2.25 * i, "• " + item, color=INK, size=7.2)
    draw_arrow(ax, 1.9, 74.0, 1.9, 18.0, color=SLATE, lw=1.2, style="-|>")
    ax.text(1.0, 46.0, "separate draws, denominators and units", color=MUTED, size=6.4, rotation=90, va="center", ha="center")
    ax.text(
        3.4,
        3.0,
        f"All layers synthetic. Prospective primary inference uses the {public_n}-label stress contrast; earlier layers and exploratory reuses are reported separately and are not pooled.",
        color=MUTED,
        size=6.9,
    )
    save_rgb(fig, "design.png")
    caption = (
        "Evidence architecture of the two paired studies across four separate evidence layers: earlier controls and "
        f"diagnostics ({pilot_worlds}-world pilot, {extension_worlds}-world recovery extension, {generative_dev}/{generative_held}-world forecast control, "
        f"{cells}-cell exact grid per cadence), original paired studies, independent validation ({validation_n} fresh labels per "
        f"study per setting), and the registered {public_n}-label prospective protocol with exploratory reuses. Units are never pooled."
    )
    alt = (
        "Evidence architecture diagram with Study I transfer protection and Study II headway regulation arranged in four "
        f"layers: earlier controls and diagnostics ({pilot_worlds}-world development pilot with 3 policies and "
        f"{riders:,} rider records per policy, {extension_worlds}-world terminal recovery extension over 5 and 20 seats at 4 offsets, "
        f"{generative_dev}/{generative_held}-world forecast control with 4 arms, and {cells}-cell exact grid per realized cadence); "
        "original paired studies (Study I interchange passenger-seconds, Study II corridor passenger-seconds, with recovery endpoints); "
        f"independent validation ({validation_n} fresh labels per study per setting, second generator and evaluator, JAX and RxInfer checks); "
        f"and the registered prospective protocol ({public_n} shared labels per study, stress primary, restoration reusing labels, "
        "exploratory two-factor grids and margins reusing the same labels post hoc)."
    )
    return caption, alt


def evidence_figure(public) -> tuple[str, str]:
    style()
    fig = plt.figure(figsize=(9.2, 5.8), dpi=200, facecolor="white")
    axes = fig.subplots(2, 1)
    fig.subplots_adjust(left=0.23, right=0.80, top=0.90, bottom=0.10, hspace=0.58)
    settings = [("stress", "Stress (primary)"), ("mechanism", "Mechanism"), ("restored", "Restored")]
    specs = [
        ("A   Study I · Transfer protection (passenger-seconds per interchange)", "primary", TEAL),
        ("B   Study II · Headway regulation (passenger-seconds per corridor)", "second", RUST),
    ]
    for ax, (title, key, color) in zip(axes, specs):
        study = public["studies"][key]
        phases = study["phases"]
        values = [phases[s]["gain"][0] for s, _ in settings]
        ses = [phases[s]["gain"][1] for s, _ in settings]
        value_digits = 2 if key == "primary" else 1
        bound = max(abs(v) + 2.1 * s for v, s in zip(values, ses)) or 1
        ax.axvline(0, color=INK, lw=1.0)
        ax.set_xlim(-1.12 * bound, 1.12 * bound)
        ax.set_ylim(2.6, -0.6)
        ax.set_yticks(range(3), [label for _, label in settings])
        ax.tick_params(axis="both", length=0, labelsize=8.8, labelcolor=INK, pad=6)
        ax.ticklabel_format(style="plain", axis="x", useOffset=False)
        ax.locator_params(axis="x", nbins=5)
        ax.set_title(title, loc="left", fontsize=10.2, color=INK, fontweight="bold", pad=9)
        for i, (setting, _) in enumerate(settings):
            v, s = values[i], ses[i]
            primary = setting == "stress"
            ax.errorbar(
                v,
                i,
                xerr=1.96 * s,
                fmt="D" if primary else "o",
                color=color,
                ecolor=color,
                elinewidth=1.3,
                capsize=4,
                markersize=7.0,
                markerfacecolor=color if primary else "white",
                markeredgecolor=color,
                markeredgewidth=1.3,
                zorder=4,
            )
            ax.text(
                1.06 * bound,
                i,
                f"{signed(v, value_digits, True)}  [{signed(v - 1.96 * s, 1, True)}, {signed(v + 1.96 * s, 1, True)}]",
                color=color if primary else MUTED,
                va="center",
                ha="left",
                fontsize=8.0,
                clip_on=False,
                weight="bold" if primary else "normal",
            )
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", lw=0.5, color=RULE)
        rec = phases["stress"]["recovery"]
        if key == "second":
            note = (
                f"Recovery endpoint stress difference: {signed(rec[0], 2)} s "
                f"(SE {fmt(rec[1], 2)}), favoring headway on spacing."
            )
        else:
            note = (
                f"Recovery endpoint stress difference: {signed(rec[0], 0)} "
                f"(SE {fmt(rec[1], 0)}); both arms shared frozen terminal queues."
            )
        ax.text(
            0.01,
            0.04,
            note,
            transform=ax.transAxes,
            color=MUTED,
            size=7.2,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5),
            zorder=6,
        )
    fig.text(
        0.5,
        0.022,
        "Paired mean gain and 95% CI (mean ± 1.96 paired SE) over 512 shared labels per study; positive gain favors the proposed policy.",
        ha="center",
        color=MUTED,
        size=7.4,
    )
    save_rgb(fig, "evidence.png")
    p_phases = public["studies"]["primary"]["phases"]
    s_phases = public["studies"]["second"]["phases"]
    n_labels = p_phases["stress"]["n"]
    caption = (
        "Prospective paired gains with 95% confidence intervals (mean plus or minus 1.96 paired standard errors) across "
        "mechanism, stress and restored settings for Study I (transfer protection, passenger-seconds per interchange) and "
        f"Study II (headway regulation, passenger-seconds per corridor), {n_labels} shared labels per study. Positive gain favors "
        "the proposed policy; stress is the registered primary endpoint."
    )
    alt = (
        f"Two-panel forest plot of prospective paired gains with 95% intervals across {n_labels} labels. "
        f"Study I: stress {fmt(p_phases['stress']['gain'][0], 2)} passenger-seconds per interchange, "
        f"mechanism {fmt(p_phases['mechanism']['gain'][0], 2)}, restored {fmt(p_phases['restored']['gain'][0], 2)}. "
        f"Study II: stress {fmt(s_phases['stress']['gain'][0], 1, True)} passenger-seconds per corridor, "
        f"mechanism {fmt(s_phases['mechanism']['gain'][0], 1, True)}, restored {fmt(s_phases['restored']['gain'][0], 1, True)}. "
        "Positive favors the proposed policy."
    )
    return caption, alt


def sensitivity_figure(ex_primary, ex_second) -> tuple[str, str]:
    style()
    fig = plt.figure(figsize=(9.2, 5.9), dpi=200, facecolor="white")
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.095, right=0.915, top=0.74, bottom=0.265, wspace=0.35)
    fig.add_artist(Line2D([0.04, 0.96], [0.955, 0.955], color=TEAL, lw=1.5, transform=fig.transFigure))
    fig.text(0.045, 0.915, "EXPLORATORY TWO-FACTOR SENSITIVITY  ·  512 REUSED LABELS PER STUDY", color=TEAL, size=8.2, weight="bold")
    fig.text(0.045, 0.855, "Exploratory sensitivity of the policy comparisons", color=INK, size=15.0, weight="bold")
    fig.text(
        0.045,
        0.812,
        "Post hoc analyses on registered stress labels; positive gain favors the proposal; error bars are one paired standard error.",
        color=MUTED,
        size=7.8,
    )
    configs = [
        (axes[0], ex_primary, "Study I · Transfer time saved", "Successor capacity", "Message accuracy", "accrued passenger-seconds per interchange"),
        (axes[1], ex_second, "Study II · Corridor time saved", "Demand", "Through load", "platform + holding passenger-seconds per corridor"),
    ]
    for ax, data, title, xlabel, legend_title, ylabel in configs:
        levels = data["levels"]
        contexts = data["contexts"]
        colors = [TEAL, RUST]
        markers = ["o", "s"]
        series = []
        for i, context in enumerate(contexts):
            cells = [c for c in data["cells"] if c["context"] == context]
            assert [c["value"] for c in cells] == levels
            series.append(
                (
                    i,
                    [c["gain"][0] for c in cells],
                    [c["gain"][1] for c in cells],
                )
            )
        lows = [m - s for _, means, ses in series for m, s in zip(means, ses)]
        highs = [m + s for _, means, ses in series for m, s in zip(means, ses)]
        span = (max(highs) - min(lows)) or 1.0
        for i, means, ses in series:
            xs = list(range(len(levels)))
            ax.errorbar(
                [x + (-0.04 if i == 0 else 0.04) for x in xs],
                means,
                yerr=ses,
                color=colors[i],
                marker=markers[i],
                linestyle="-" if i == 0 else "--",
                linewidth=1.5,
                capsize=3,
                markersize=6,
                markerfacecolor=colors[i] if i == 0 else "white",
                markeredgewidth=1.2,
                label=f"{contexts[i]:g}",
                zorder=4,
            )
            ax.annotate(
                fmt(means[-1], 1),
                (xs[-1] + (-0.04 if i == 0 else 0.04), means[-1]),
                xytext=(4, 9 if i == 0 else -13),
                textcoords="offset points",
                color=colors[i],
                fontsize=7.4,
                ha="left",
                va="center",
                weight="bold",
                clip_on=False,
                zorder=6,
            )
        ax.axhline(0, color=INK, lw=1.0)
        ax.set_xticks(range(len(levels)), [f"{v:g}" for v in levels])
        ax.set_xlim(-0.4, len(levels) - 0.3)
        ax.set_ylim(min(lows) - 0.10 * span, max(highs) + 0.20 * span)
        ax.set_title(title, loc="left", fontsize=10.2, color=INK, fontweight="bold", pad=10)
        ax.set_xlabel(xlabel, fontsize=9.0, labelpad=6)
        ax.set_ylabel(ylabel, fontsize=8.0, labelpad=6)
        ax.grid(axis="y", color=RULE, lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(axis="both", length=0, labelsize=8.5, pad=5)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=2, frameon=False, fontsize=7.8, title=legend_title, title_fontsize=7.8)
        inter = data["interaction"]
        inter_digits = 3 if abs(inter[0]) < 100 else 1
        ax.text(
            0.01,
            0.98,
            f"interaction {signed(inter[0], inter_digits, True)} (SE {fmt(inter[1], 3)})  ·  n = {data['n']} labels",
            transform=ax.transAxes,
            color=INK,
            fontsize=7.4,
            va="top",
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5),
            zorder=8,
        )
    fig.text(
        0.5,
        0.022,
        "All parameters outside the two named controls remain at registered stress values; lines guide the eye and do not specify an interpolation law.",
        ha="center",
        color=MUTED,
        size=7.0,
    )
    save_rgb(fig, "sensitivity.png")
    p_inter = ex_primary["interaction"]
    s_inter = ex_second["interaction"]
    p_text = f"{signed(p_inter[0], 3, True)}, SE {fmt(p_inter[1], 3)}"
    s_text = f"{signed(s_inter[0], 1, True)}, SE {fmt(s_inter[1], 3)}"
    n_labels = ex_primary["n"]
    p_contexts = " and ".join(f"{c:g}" for c in ex_primary["contexts"])
    s_contexts = " and ".join(f"{c:g}" for c in ex_second["contexts"])
    p_levels = f"{ex_primary['levels'][0]:g} to {ex_primary['levels'][-1]:g}"
    s_levels = f"{ex_second['levels'][0]:g} to {ex_second['levels'][-1]:g}"
    caption = (
        "Exploratory two-factor sensitivity grids on the 512 registered labels per study. Points are paired mean gains with "
        "one paired standard error; positive gain favors the proposal (forecast-gap in Study I, headway holding in Study II). "
        f"In Study I the capacity benefit is smaller at weaker message accuracy (interaction {p_text}); in Study II "
        f"lowering demand and removing initial through riders reverses the ranking (interaction {s_text})."
    )
    alt = (
        "Two-panel line plot of exploratory gains by factor level. Study I panels plot gain versus successor capacity "
        f"{p_levels} for message accuracy {p_contexts}; Study II plots gain versus demand {s_levels} for through load "
        f"{s_contexts}. Both show one-standard-error bars, zero lines, interaction estimates ({p_text}; "
        f"{s_text}) and n={n_labels} labels."
    )
    return caption, alt


# ---------------------------------------------------------------------------
# Plates, chapters, registry and config


def set_chapter_image(chapter: str, filename: str, caption: str, label: str, alt: str, width: str) -> None:
    path = PAPER / chapter
    lines = path.read_text().splitlines()
    tag = f"(figures/{filename})"
    matches = [i for i, line in enumerate(lines) if tag in line]
    if len(matches) != 1:
        raise ValueError(f"Expected one image line for {filename} in {chapter}, found {len(matches)}")
    lines[matches[0]] = f'![{caption}](figures/{filename}){{#{label} width={width} fig-alt="{alt}"}}'
    path.write_text("\n".join(lines) + "\n")


def plate_metadata(pilot: dict, robust: dict, extension: dict, generative: dict) -> dict[str, tuple[str, str]]:
    worlds = pilot["worlds"]
    n_worlds = len(worlds)
    riders = sum(w["policies"]["timetable"]["passenger_count"] for w in worlds)
    deltas = pilot["paired_transfer_aware_minus_baseline"]
    ta_tt = sum(r["delta_passenger_seconds"] / 60 for r in deltas["timetable"]) / n_worlds
    ta_hw = sum(r["delta_passenger_seconds"] / 60 for r in deltas["headway"]) / n_worlds
    panels = pilot["panels"]
    values = [panel["values"] for panel in panels]
    spread = max(values[2]) - min(values[2])
    tie = float(Fraction(robust["overall"]["finite_nonnegative_tie_seconds"]))
    return {
        "panel-1.png": (
            (
                f"Passenger-minutes per world across {n_worlds} matched synthetic development worlds ({riders:,} rider records per policy). "
                "Points show world totals, large markers mark policy means, and the transfer-aware rule averages "
                f"{abs(ta_tt):.1f} passenger-minutes "
                f"less than timetable dispatch and {abs(ta_hw):.1f} less than headway dispatch; lower is better."
            ),
            (
                "Paired dot plot of passenger delay per world for Timetable mean "
                f"{fmt(values[0][0], 2)}, Headway {fmt(values[0][1], 2)}, and Transfer-aware "
                f"{fmt(values[0][2], 2)} passenger-minutes across {n_worlds} matched worlds; "
                f"transfer-aware minus timetable mean {signed(ta_tt, 1)} passenger-minutes "
                f"and minus headway mean {signed(ta_hw, 1)} passenger-minutes."
            ),
        ),
        "panel-2.png": (
            (
                "Mean riders per world who missed a scheduled connection they could have made under the published timetable, "
                f"across {n_worlds} matched development worlds. Large markers mark policy means; headway dispatch records the fewest missed "
                f"planned connections ({fmt(values[1][1], 1)}) and timetable dispatch the most ({fmt(values[1][0], 1)}); lower is better."
            ),
            (
                "Dot plot of missed planned connections per world in riders for Timetable mean "
                f"{fmt(values[1][0], 1)}, Headway {fmt(values[1][1], 1)}, and "
                f"Transfer-aware {fmt(values[1][2], 1)} across {n_worlds} matched worlds."
            ),
        ),
        "panel-3.png": (
            (
                "Within-world 95th-percentile passenger delay in seconds, averaged across "
                f"{n_worlds} matched development worlds. Thin "
                "lines join the same world across policies and large markers mark policy means; the three means differ by at most "
                f"{spread:.1f} seconds while individual worlds vary more widely."
            ),
            (
                "Connected dot plot of within-world 95th-percentile delay across Timetable mean "
                f"{fmt(values[2][0], 1)}, Headway {fmt(values[2][1], 1)}, and "
                f"Transfer-aware {fmt(values[2][2], 1)} seconds for {n_worlds} matched worlds."
            ),
        ),
        "panel-4.png": (
            (
                "Riders left at the interchange when all service has ended, across "
                f"{n_worlds} matched development worlds. Large markers mark "
                "policy means; headway dispatch leaves the fewest unresolved journeys "
                f"({fmt(values[3][1], 1)}) and timetable dispatch the most "
                f"({fmt(values[3][0], 1)}). Every unresolved rider remains in the ledger, and the mean policy ranking reverses at an unresolved-rider "
                f"penalty of {fmt(tie, 1)} seconds."
            ),
            (
                "Dot plot of unresolved journeys at closing in riders for Timetable mean "
                f"{fmt(values[3][0], 1)}, Headway {fmt(values[3][1], 1)}, and Transfer-aware "
                f"{fmt(values[3][2], 1)} across {n_worlds} matched worlds."
            ),
        ),
    }


def main() -> None:
    FIG.mkdir(exist_ok=True, parents=True)
    record = load("publication.json")
    edition = load("scripts/edition.json")
    pilot = load("evidence/pilot.json")
    robustness = load("evidence/robustness.json")
    extension = load("evidence/extension.json")
    generative = load("evidence/generative.json")
    public = load("evidence/public-summary.json")
    validation = load("evidence/validation-summary.json")
    primary_orig = load("evidence/primary.json")
    second_orig = load("evidence/second.json")
    domain_check = load("evidence/domain-check.json")
    ex_primary = load("exploratory/primary.json")
    ex_second = load("exploratory/second.json")

    cover(record, edition, public, robustness, pilot, extension)
    plate_result = plates(pilot, edition, robustness)

    registry = []
    plate_meta = plate_metadata(pilot, robustness, extension, generative)
    for k, (md_name, title, p_caption, label) in enumerate(plate_result, 1):
        caption, alt = plate_meta[f"panel-{k}.png"]
        md = f"# {title}\n\n![{caption}](figures/panel-{k}.png){{#{label} width=100% fig-alt=\"{alt}\"}}\n"
        (PAPER / md_name).write_text(md)
        registry.append(
            {
                "filename": f"panel-{k}.png",
                "caption": caption,
                "label": label,
                "metadata": {"alt_text": alt},
                "generated_by": "scripts/illustrate.py",
            }
        )

    metadata = {}
    metadata["design.png"] = design_figure(pilot, robustness, extension, generative, public, validation, domain_check)
    metadata["evidence.png"] = evidence_figure(public)
    metadata["panel-5.png"] = panel5(robustness)
    metadata["panel-6.png"] = panel6(extension)
    metadata["panel-7.png"] = panel7(generative)
    metadata["paired.png"] = paired_figure(primary_orig, second_orig, validation["primary"], validation["second"])
    metadata["sensitivity.png"] = sensitivity_figure(ex_primary, ex_second)

    def apply(chapter, filename, label, width):
        caption, alt = metadata[filename]
        set_chapter_image(chapter, filename, caption, label, alt, width)

    apply("02_methods.md", "design.png", "fig:design", "100%")
    apply("03_results.md", "evidence.png", "fig:evidence", "100%")
    apply("03_results.md", "panel-5.png", "fig:panel5", "94%")
    apply("03_results.md", "panel-6.png", "fig:panel6", "94%")
    apply("04_discussion.md", "paired.png", "fig:paired", "100%")
    apply("04_discussion.md", "sensitivity.png", "fig:sensitivity", "100%")
    apply("05_reproducibility.md", "panel-7.png", "fig:panel7", "94%")

    # Registry in manuscript reading order.
    plate_entries = {r["label"]: r for r in registry}
    order = [
        ("panel-1.png", "fig:panel1"),
        ("panel-2.png", "fig:panel2"),
        ("panel-3.png", "fig:panel3"),
        ("panel-4.png", "fig:panel4"),
        ("design.png", "fig:design"),
        ("evidence.png", "fig:evidence"),
        ("panel-5.png", "fig:panel5"),
        ("panel-6.png", "fig:panel6"),
        ("paired.png", "fig:paired"),
        ("sensitivity.png", "fig:sensitivity"),
        ("panel-7.png", "fig:panel7"),
    ]
    ordered_registry = []
    for filename, label in order:
        if label in plate_entries:
            ordered_registry.append(plate_entries[label])
        else:
            caption, alt = metadata[filename]
            ordered_registry.append(
                {
                    "filename": filename,
                    "caption": caption,
                    "label": label,
                    "metadata": {"alt_text": alt},
                    "generated_by": "scripts/illustrate.py",
                }
            )
    (FIG / "figure_registry.json").write_text(
        json.dumps(
            {
                "schema_version": "template-infrastructure-figure-registry-v1",
                "figures": ordered_registry,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )

    out = ROOT / "output/figures"
    out.mkdir(parents=True, exist_ok=True)
    for f in FIG.iterdir():
        if f.suffix in (".png", ".json"):
            shutil.copyfile(f, out / f.name)

    cfg_path = PAPER / "config.yaml"
    import yaml

    cfg = yaml.safe_load(cfg_path.read_text())
    cfg["paper"]["title"] = record["title"]
    cfg["paper"]["cover"]["image"] = "docs/manuscript/figures/cover.png"
    cfg["paper"]["cover"]["alt"] = record["alt"]
    cfg["publication"] = {"release_status": "published", "doi": record["doi"]}
    cfg_path.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True, width=1000))


def registry_lookup(registry: list[dict], label: str) -> tuple[str, str]:
    entry = next(r for r in registry if r["label"] == label)
    return entry["caption"], entry["metadata"]["alt_text"]


if __name__ == "__main__":
    main()
