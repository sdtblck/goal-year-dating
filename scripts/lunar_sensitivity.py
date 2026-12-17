"""Check whether the best goal year of each candidate survives changes to the error model."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls

_CLAIMS = {"X600142": 158, "X600165": 255, "X600117": 97, "X600132": 146, "X600166": 166, "X600172": 168, "X600042": 150}
_BASE = (dict(ls._OFFSET), dict(ls._SIGMA), ls._OUTLIER)


def _variants() -> dict[str, tuple[dict[str, float], dict[str, float], float]]:
    offset, sigma, outlier = _BASE
    return {
        "baseline": (offset, sigma, outlier),
        "sigma x1.5": (offset, {k: v * 1.5 for k, v in sigma.items()}, outlier),
        "sigma x0.75": (offset, {k: v * 0.75 for k, v in sigma.items()}, outlier),
        "outliers 20%": (offset, sigma, 0.20),
        "outliers 3%": (offset, sigma, 0.03),
        "no offsets": ({k: 0.0 for k in offset}, sigma, outlier),
        "offsets x1.5": ({k: v * 1.5 for k, v in offset.items()}, sigma, outlier),
    }


def main() -> None:
    t = ls.tables()
    sections = {}
    for line in Path("data/goal_year_texts.jsonl").open():
        r = json.loads(line)
        if r["tablet"] in _CLAIMS:
            sections[r["tablet"]] = (r["catalogue"]["museum_no"], ls.largest_section(" ".join(x["translation"] for x in r["lines"] if x.get("translation"))))
    for name, (offset, sigma, outlier) in _variants().items():
        ls._OFFSET, ls._SIGMA, ls._OUTLIER = offset, sigma, outlier
        row = []
        for tablet, (museum, section) in sections.items():
            scores = {y: s for y, s in ls.anchored_scores(section, t).items() if 50 <= y <= 260}
            ranked = sorted(scores, key=scores.get, reverse=True)
            claim = _CLAIMS[tablet]
            row.append(f"{museum}: rank {ranked.index(claim) + 1}, margin {scores[claim] - max(s for y, s in scores.items() if y != claim):+.1f}")
        print(f"{name:13s} | " + " | ".join(row), flush=True)


if __name__ == "__main__":
    main()
