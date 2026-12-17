"""Rank observation years for each run of ascending months in the given texts (data of the year itself)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls


def main() -> None:
    t = ls.tables()
    wanted = set(sys.argv[2:])
    for line in Path(sys.argv[1]).open():
        r = json.loads(line)
        if r["tablet"] not in wanted:
            continue
        text = " ".join(x["translation"] for x in r["lines"] if x.get("translation"))
        print("==", r["tablet"], r["catalogue"]["designation"], r["catalogue"]["museum_no"])
        for section in ls.read_months(text):
            for chain in ls.chains(section):
                n = sum(1 for mo in chain for it in mo.items if it.low >= 0)
                if n < 4 or not any(mo.name for mo in chain):
                    continue
                scores = ls.anchored_scores(chain, t, direct=True)
                ranked = sorted(scores, key=scores.get, reverse=True)
                print(
                    f"   items={n:2d} months={[mo.name for mo in chain]} top: {[(y, round(scores[y] - scores[ranked[0]], 1)) for y in ranked[:5]]}", flush=True
                )


if __name__ == "__main__":
    main()
