"""Draw the figures of the report with matplotlib. Each function returns inline SVG."""

import io
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

_BLUE, _LIGHT_BLUE, _ORANGE = "#257de0", "#9dc8f7", "#f47230"
_INK, _MUTED, _GRID = "#191919", "#666666", "#e4e4e4"

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 9,
        "svg.fonttype": "none",
        "text.color": _INK,
        "axes.edgecolor": _GRID,
        "axes.labelcolor": _INK,
        "xtick.color": _MUTED,
        "ytick.color": _MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def _svg(fig: Figure, label: str) -> str:
    buf = io.StringIO()
    fig.savefig(buf, format="svg", bbox_inches="tight")
    plt.close(fig)
    svg = buf.getvalue()
    svg = svg[svg.index("<svg") :]
    svg = re.sub(
        r'width="[\d.]+pt" height="[\d.]+pt"',
        f'role="img" aria-label="{label}" style="width:100%;height:auto"',
        svg,
        count=1,
    )
    return svg


def lunar_six() -> str:
    """Draw the three times of the month when the scribes measured the six intervals."""
    groups = [
        (1, "Day 1", "new crescent, evening", ["sunset to moonset"]),
        (
            14,
            "Days 12 to 16",
            "around full moon,\nevening and morning",
            [
                "moonrise to sunset",
                "sunset to moonrise",
                "moonset to sunrise",
                "sunrise to moonset",
            ],
        ),
        (27, "Days 26 to 28", "last crescent, morning", ["moonrise to sunrise"]),
    ]
    fig, ax = plt.subplots(figsize=(7.4, 2.0))
    ax.plot([0, 29.5], [0, 0], color=_MUTED, lw=1.2, zorder=1)
    for day, days, when, kinds in groups:
        ax.scatter(
            [day], [0], s=90, color=_BLUE, edgecolor="white", linewidth=2, zorder=2
        )
        ax.text(day, 0.5, days, ha="center", va="bottom", fontweight="bold")
        ax.text(day, -0.5, when, ha="center", va="top", color=_MUTED)
        ax.text(day, -2.1, "\n".join(kinds), ha="center", va="top", linespacing=1.5)
    ax.text(0, 1.5, "One Babylonian month (29 or 30 days)", color=_MUTED, va="bottom")
    ax.set_xlim(-4, 32)
    ax.set_ylim(-5.6, 2.2)
    ax.axis("off")
    return _svg(
        fig,
        "The six lunar intervals and the days of the month when the scribes measured them",
    )


def fit_example(example: dict, museum: str) -> str:
    """Draw tablet value against computed value for the three best goal years."""
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.3), sharey=True)
    names = {"best": "best goal year", "second": "second best", "third": "third best"}
    for ax, key in zip(axes, names, strict=True):
        e = example[key]
        diffs = sorted(abs(r["text"] - r["computed"]) for r in e["rows"])
        close = sum(d <= 1.5 for d in diffs)
        ax.plot([0, 30], [0, 30], color=_MUTED, lw=1, zorder=1)
        ax.fill_between([0, 30], [-1.5, 28.5], [1.5, 31.5], color=_GRID, lw=0, zorder=0)
        ax.scatter(
            [r["text"] for r in e["rows"]],
            [max(r["computed"], 0) for r in e["rows"]],
            s=34,
            color=_BLUE,
            edgecolor="white",
            linewidth=1.3,
            zorder=3,
            clip_on=False,
        )
        ax.set_title(
            f"SE {e['goal']}, {names[key]}\n\n",
            loc="left",
            fontweight="bold",
            fontsize=10,
        )
        score = "score: the best" if key == "best" else f"score: {e['gap']:.1f} lower"
        ax.text(
            0,
            1.03,
            f"{close} of {len(diffs)} within 1.5°\n{score}",
            transform=ax.transAxes,
            color=_MUTED,
            va="bottom",
            linespacing=1.4,
        )
        ax.set_xlim(0, 30)
        ax.set_ylim(0, 30)
        ax.set_aspect("equal")
        ticks = [0, 10, 20, 30]
        ax.set_xticks(ticks, ["0°", "10°", "20°", "30°"])
        ax.set_yticks(ticks, ["0°", "10°", "20°", "30°"])
        ax.grid(color=_GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.set_xlabel("Value on the tablet")
        ax.tick_params(length=0)
    axes[0].set_ylabel("Computed value")
    fig.subplots_adjust(wspace=0.12)
    return _svg(
        fig,
        f"Intervals of {museum}: value on the tablet against computed value, for three goal years",
    )


def score_curves(curves: dict, order: list[str]) -> str:
    """Draw the score of each goal year for each fragment, relative to the best year."""
    fig, axes = plt.subplots(
        len(order), 1, figsize=(7.4, 1.25 * len(order)), sharex=True
    )
    for ax, tablet in zip(axes, order, strict=True):
        c = curves[tablet]
        ranked = sorted(zip(c["scores"], c["years"], strict=True), reverse=True)
        (_, best), (gap, second) = ranked[0], ranked[1]
        ax.vlines(
            c["years"],
            -30,
            [max(s, -30) for s in c["scores"]],
            color=_LIGHT_BLUE,
            lw=1.6,
        )
        ax.vlines([best], -30, 0, color=_BLUE, lw=2.4)
        ax.scatter(
            [best],
            [0],
            s=38,
            color=_BLUE,
            edgecolor="white",
            linewidth=1.5,
            zorder=3,
            clip_on=False,
        )
        side = -1 if best > 200 else 1
        ax.annotate(
            f"SE {best}",
            (best, 0),
            xytext=(6 * side, -3),
            textcoords="offset points",
            ha="left" if side > 0 else "right",
            va="top",
            fontweight="bold",
        )
        ax.text(
            -0.005,
            0.5,
            f"{c['museum']}\nsecond best: SE {second},\n{-gap:.1f} lower",
            transform=ax.transAxes,
            ha="right",
            va="center",
            linespacing=1.4,
        )
        ax.set_ylim(-30, 2)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_color(_MUTED)
        ax.tick_params(length=0)
    axes[-1].set_xlim(48, 262)
    axes[-1].set_xticks(range(50, 261, 30), [f"SE {y}" for y in range(50, 261, 30)])
    axes[-1].set_xlabel("Candidate goal year")
    fig.subplots_adjust(hspace=0.25)
    return _svg(fig, "Score of each candidate goal year for the five fragments")


_BINS = [
    (0, 1, "0–1"),
    (1, 2, "1–2"),
    (2, 3.5, "2–3.5"),
    (3.5, 5, "3.5–5"),
    (5, 10, "5–10"),
    (10, 1e9, "10+"),
]


def validation(data: dict) -> str:
    """Draw how many dated tablets and pieces got the right goal year, by margin."""
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.0), sharey=True)
    for ax, (key, title) in zip(
        axes,
        (
            ("tablets", "Whole dated tablets"),
            ("pieces", "Two-month pieces of dated tablets"),
        ),
        strict=True,
    ):
        for b, (lo, hi, _) in enumerate(_BINS):
            items = [d for d in data[key] if lo <= d["margin"] < hi]
            right = sum(d["right"] for d in items)
            wrong = len(items) - right
            ax.bar(
                b,
                right,
                width=0.42,
                color=_BLUE,
                label="right goal year" if b == 0 else None,
            )
            ax.bar(
                b,
                wrong,
                bottom=right + 0.25 if right else 0,
                width=0.42,
                color=_ORANGE,
                label="wrong goal year" if b == 0 else None,
            )
            ax.text(
                b,
                len(items) + (0.25 if right and wrong else 0) + 0.5,
                f"{right} of {len(items)}",
                ha="center",
                va="bottom",
            )
        ax.axvline(3.5, color=_MUTED, lw=1)
        ax.text(3.6, 33.5, "we claim a date\nonly here", color=_MUTED, va="top")
        ax.set_title(title, loc="left", fontweight="bold", fontsize=10)
        ax.set_xticks(range(len(_BINS)), [b[2] for b in _BINS])
        ax.set_xlabel("Margin")
        ax.set_ylim(0, 34)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_color(_MUTED)
        ax.tick_params(length=0)
    axes[0].legend(frameon=False, loc="upper left", handlelength=1, handleheight=1)
    fig.subplots_adjust(wspace=0.06)
    return _svg(fig, "Right and wrong goal years for dated tablets, by margin")
