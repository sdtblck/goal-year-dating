"""Rank goal years for each Goal-Year Text from its largest lunar section. Writes one JSON line per text."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls


def main() -> None:
    t = ls.tables()
    with Path(sys.argv[2]).open("w") as fh:
        for line in Path(sys.argv[1]).open():
            r = json.loads(line)
            c = r["catalogue"]
            chain = ls.largest_section(" ".join(x["translation"] for x in r["lines"] if x.get("translation")))
            n = sum(1 for mo in chain for it in mo.items if it.low >= 0) if chain else 0
            if n < 4:
                continue
            scores = ls.anchored_scores(chain, t) if any(mo.name for mo in chain) else ls.goal_year_scores(chain, t)
            fh.write(
                json.dumps(
                    {
                        "tablet": r["tablet"],
                        "name": c["designation"],
                        "museum": c["museum_no"],
                        "goal_year": c.get("goal_year"),
                        "items": n,
                        "months": [mo.name for mo in chain],
                        "scores": scores,
                    }
                )
                + "\n"
            )
            g = re.fullmatch(r"SE (\d+)", c.get("goal_year") or "")
            ranked = sorted(scores, key=scores.get, reverse=True)
            note = ""
            if g:
                goal = 118 if r["tablet"] == "X600020" else int(g.group(1))  # catalogue typo; the text says SE 118
                note = f"true rank {ranked.index(goal) + 1 if goal in scores else None} gap_to_best {scores[ranked[0]] - scores.get(goal, -99):.1f}"
            print(
                r["tablet"],
                c["designation"],
                c.get("goal_year"),
                f"items={n}",
                "top:",
                [(y, round(scores[y] - scores[ranked[0]], 1)) for y in ranked[:5]],
                note,
                flush=True,
            )


if __name__ == "__main__":
    main()
