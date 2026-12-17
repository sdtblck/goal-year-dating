"""Estimate how often a small fragment gets the wrong goal year: cut two-month pieces from dated texts."""

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls

_LOW, _HIGH = 50, 260


def main() -> None:
    t = ls.tables()
    rng = random.Random(0)
    for line in Path(sys.argv[1]).open():
        r = json.loads(line)
        g = re.fullmatch(r"SE (\d+)", r["catalogue"].get("goal_year") or "")
        if not g:
            continue
        goal = 118 if r["tablet"] == "X600020" else int(g.group(1))
        section = ls.largest_section(" ".join(x["translation"] for x in r["lines"] if x.get("translation")))
        if section is None or len(section) < 4:
            continue
        starts = rng.sample(range(len(section) - 1), min(4, len(section) - 1))
        for i in starts:
            piece = section[i : i + 2]
            n = sum(1 for mo in piece for it in mo.items if it.low >= 0)
            if n < 6 or not any(mo.name for mo in piece):
                continue
            scores = {y: s for y, s in ls.anchored_scores(piece, t).items() if _LOW <= y <= _HIGH}
            ranked = sorted(scores, key=scores.get, reverse=True)
            print(r["tablet"], goal, n, round(scores[ranked[0]] - scores[ranked[1]], 2), ranked[0] == goal, ranked.index(goal) + 1, flush=True)


if __name__ == "__main__":
    main()
