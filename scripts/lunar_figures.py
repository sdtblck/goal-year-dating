"""Write the data for the figures of the report to data/lunar_figures.json."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls

_CLAIMS = {
    "X600142": 158,
    "X600165": 255,
    "X600117": 97,
    "X600132": 146,
    "X600166": 166,
}
_LOW, _HIGH = 50, 260
_EXAMPLE = "X600165"


def _fit_rows(
    section: list, goal: int, t: dict, idx: object, positions: dict
) -> list[dict]:
    rows = []
    for mo, options in zip(
        section, ls._month_positions(section, goal - 311, positions), strict=True
    ):
        scores = ls.month_scores(mo, t)
        i0 = max(
            (int(idx[q - 223]) + d for q in options for d in (-2, -1, 0, 1, 2)),
            key=lambda i: scores[i],
        )
        for it in mo.items:
            if it.low < 0 or (it.day is None and it.kind != "sunset to moonset"):
                continue
            pred, evening = ls.predicted(it.kind, t)
            k = (
                i0
                if it.kind == "sunset to moonset"
                else i0 + (it.day - 1 if evening else it.day)
            )
            rows.append(
                {
                    "kind": it.kind,
                    "text": it.low,
                    "computed": round(float(pred[k] + ls._OFFSET[it.kind]), 1),
                }
            )
    return rows


def _validation() -> dict:
    pieces = []
    for line in Path("data/lunar_subsample.txt").read_text().splitlines():
        f = line.split()
        if len(f) == 6 and f[4] in ("True", "False"):
            pieces.append({"margin": float(f[3]), "right": f[4] == "True"})
    tablets = []
    for line in Path("data/lunar_show.txt").read_text().splitlines():
        m = re.search(r"margin\s+([\d.]+) .*\] (OK|WRONG)", line)
        if m:
            tablets.append({"margin": float(m.group(1)), "right": m.group(2) == "OK"})
    return {"pieces": pieces, "tablets": tablets}


def main() -> None:
    t = ls.tables()
    idx, names = ls._calendar_index()
    positions = {key: k for k, key in enumerate(names)}
    curves = {}
    for line in Path("data/lunar_rank.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["tablet"] in _CLAIMS:
            scores = {
                int(y): s for y, s in r["scores"].items() if _LOW <= int(y) <= _HIGH
            }
            best = max(scores.values())
            curves[r["tablet"]] = {
                "museum": r["museum"],
                "goal": _CLAIMS[r["tablet"]],
                "years": sorted(scores),
                "scores": [round(scores[y] - best, 2) for y in sorted(scores)],
            }
    example = {}
    for line in Path("data/goal_year_texts.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["tablet"] == _EXAMPLE:
            section = ls.largest_section(
                " ".join(x["translation"] for x in r["lines"] if x.get("translation"))
            )
            assert section is not None
            c = curves[_EXAMPLE]
            ranked = sorted(zip(c["scores"], c["years"], strict=True), reverse=True)
            for label, (gap, year) in zip(
                ("best", "second", "third"), ranked, strict=False
            ):
                example[label] = {
                    "goal": year,
                    "gap": -gap,
                    "rows": _fit_rows(section, year, t, idx, positions),
                }
    out = {"curves": curves, "example": example, "validation": _validation()}
    Path("data/lunar_figures.json").write_text(json.dumps(out))
    v = out["validation"]
    print({k: (len(x), sum(p["right"] for p in x)) for k, x in v.items()})
    print({k: (e["goal"], len(e["rows"])) for k, e in example.items()})
    print({k: min(c["scores"]) for k, c in curves.items()})


if __name__ == "__main__":
    main()
