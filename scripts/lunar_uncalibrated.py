"""Repeat the validation with no calibration: zero offsets and one error size for each kind of interval."""

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls

_LOW, _HIGH = 50, 260
_CLAIMS = {"X600142": 158, "X600165": 255, "X600117": 97, "X600132": 146, "X600166": 166}


def _ranked(section: list, t: ls.Tables) -> tuple[list[int], float]:
    scores = {y: s for y, s in ls.anchored_scores(section, t).items() if _LOW <= y <= _HIGH}
    ranked = sorted(scores, key=lambda y: scores[y], reverse=True)
    return ranked, scores[ranked[0]] - scores[ranked[1]]


def main() -> None:
    ls._OFFSET = {k: 0.0 for k in ls._OFFSET}
    ls._SIGMA = {k: 1.5 for k in ls._SIGMA}
    t = ls.tables()
    rng = random.Random(0)
    whole, pieces = [], []
    for line in Path("data/goal_year_texts.jsonl").read_text().splitlines():
        r = json.loads(line)
        section = ls.largest_section(" ".join(x["translation"] for x in r["lines"] if x.get("translation")))
        if section is None or sum(1 for mo in section for it in mo.items if it.low >= 0) < 4 or not any(mo.name for mo in section):
            continue
        if r["tablet"] in _CLAIMS:
            ranked, margin = _ranked(section, t)
            claim = _CLAIMS[r["tablet"]]
            print(f"claim {r['catalogue']['museum_no']}: SE {claim} has rank {ranked.index(claim) + 1}; best SE {ranked[0]}, margin {margin:.1f}", flush=True)
        g = re.fullmatch(r"SE (\d+)", r["catalogue"].get("goal_year") or "")
        if not g:
            continue
        goal = 118 if r["tablet"] == "X600020" else int(g.group(1))
        ranked, margin = _ranked(section, t)
        whole.append((margin, ranked[0] == goal))
        if len(section) < 4:
            continue
        for i in rng.sample(range(len(section) - 1), min(4, len(section) - 1)):
            piece = section[i : i + 2]
            if sum(1 for mo in piece for it in mo.items if it.low >= 0) < 6 or not any(mo.name for mo in piece):
                continue
            ranked, margin = _ranked(piece, t)
            pieces.append((margin, ranked[0] == goal))
    for label, rows in (("whole tablets", whole), ("two-month pieces", pieces)):
        for limit in (3.5, 5.0):
            kept = [right for margin, right in rows if margin >= limit]
            print(f"{label}: {len(rows)} cases; margin >= {limit}: {sum(kept)} right of {len(kept)}")


if __name__ == "__main__":
    main()
