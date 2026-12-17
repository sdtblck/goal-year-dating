"""Write the data for the interactive figures of the report to data/lunar_figures.json."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls

_CLAIMS = {"X600142": 158, "X600165": 255, "X600117": 97, "X600132": 146, "X600166": 166}
_LOW, _HIGH = 50, 260
_KINDS = ["sunset to moonset", "moonset to sunrise", "sunrise to moonset", "moonrise to sunset", "sunset to moonrise", "moonrise to sunrise"]


def _fit_rows(section: list, goal: int, t: dict, idx: object, positions: dict) -> list[list[float]]:
    """Return [kind index, tablet value, computed value] for each readable interval."""
    rows = []
    for mo, options in zip(section, ls._month_positions(section, goal - 311, positions), strict=True):
        scores = ls.month_scores(mo, t)
        i0 = max((int(idx[q - 223]) + d for q in options for d in (-2, -1, 0, 1, 2)), key=lambda i: scores[i])
        for it in mo.items:
            if it.low < 0 or (it.day is None and it.kind != "sunset to moonset"):
                continue
            pred, evening = ls.predicted(it.kind, t)
            k = i0 if it.kind == "sunset to moonset" else i0 + (it.day - 1 if evening else it.day)
            rows.append([_KINDS.index(it.kind), round(it.low, 2), round(float(pred[k] + ls._OFFSET[it.kind]), 1)])
    return rows


def _validation() -> dict:
    pieces = []
    for line in Path("data/lunar_subsample.txt").read_text().splitlines():
        f = line.split()
        if len(f) == 6 and f[4] in ("True", "False"):
            pieces.append([float(f[3]), int(f[4] == "True")])
    tablets = []
    for line in Path("data/lunar_show.txt").read_text().splitlines():
        m = re.search(r"margin\s+([\d.]+) .*\] (OK|WRONG)", line)
        if m:
            tablets.append([float(m.group(1)), int(m.group(2) == "OK")])
    crossfit = [[float(f[1]), int(f[2] == "True")] for f in (line.split() for line in Path("data/lunar_crossfit.txt").read_text().splitlines())]
    return {"pieces": pieces, "tablets": tablets, "crossfit": crossfit}


def main() -> None:
    t = ls.tables()
    idx, names = ls._calendar_index()
    positions = {key: k for k, key in enumerate(names)}
    ranks = {}
    for line in Path("data/lunar_rank.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["tablet"] in _CLAIMS:
            ranks[r["tablet"]] = r
    fragments = {}
    for line in Path("data/goal_year_texts.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["tablet"] not in _CLAIMS:
            continue
        section = ls.largest_section(" ".join(x["translation"] for x in r["lines"] if x.get("translation")))
        assert section is not None
        scores = {int(y): s for y, s in ranks[r["tablet"]]["scores"].items() if _LOW <= int(y) <= _HIGH}
        best = max(scores.values())
        fits: dict[int, list[list[float]]] = {}
        failed = 0
        for year in sorted(scores):
            try:
                fits[year] = _fit_rows(section, year, t, idx, positions)
            except (ValueError, IndexError, KeyError):
                failed += 1
        fragments[r["tablet"]] = {
            "museum": r["catalogue"]["museum_no"],
            "goal": _CLAIMS[r["tablet"]],
            "first": _LOW,
            "scores": [round(scores[y] - best, 1) for y in sorted(scores)],
            "fits": fits,
        }
        print(r["tablet"], r["catalogue"]["museum_no"], "years with a fit:", len(fits), "failed:", failed)
    out = {"kinds": _KINDS, "fragments": fragments, "validation": _validation()}
    Path("data/lunar_figures.json").write_text(json.dumps(out, separators=(",", ":")))
    print(Path("data/lunar_figures.json").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
