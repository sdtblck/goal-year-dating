"""Show the ranked goal years of each text inside the range of years that Goal-Year Texts cover."""

import json
import re
import sys
from pathlib import Path

_LOW, _HIGH = 50, 260  # dated Goal-Year Texts have goal years SE 75 to SE 245


def main() -> None:
    rows = []
    for line in Path(sys.argv[1]).open():
        r = json.loads(line)
        scores = {int(y): s for y, s in r["scores"].items() if _LOW <= int(y) <= _HIGH}
        ranked = sorted(scores, key=scores.get, reverse=True)
        margin = scores[ranked[0]] - scores[ranked[1]]
        g = re.fullmatch(r"SE (\d+)", r["goal_year"] or "")
        truth = ""
        if g:
            goal = 118 if r["tablet"] == "X600020" else int(g.group(1))
            truth = "OK" if ranked[0] == goal else f"WRONG (true rank {ranked.index(goal) + 1})"
        rows.append(
            (
                margin,
                f"{r['tablet']} {r['name']:12s} {r['museum'][:24]:24s} goal={r['goal_year']!s:11s} items={r['items']:2d} best SE {ranked[0]} margin {margin:5.1f} "
                f"next {[(y, round(scores[y] - scores[ranked[0]], 1)) for y in ranked[1:4]]} {truth}",
            )
        )
    for _, row in sorted(rows, reverse=True):
        print(row)


if __name__ == "__main__":
    main()
