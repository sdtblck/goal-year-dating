"""Rank observation years for each section of the lunar texts of ADART V (data of the year itself)."""

import json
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
            text = " ".join(x["translation"] for x in r["lines"] if x.get("translation"))
            for si, section in enumerate(ls.read_months(text)):
                n = sum(1 for mo in section for it in mo.items if it.low >= 0)
                if n < 8 or not any(mo.name for mo in section):
                    continue
                scores = ls.anchored_scores(section, t, direct=True)
                ranked = sorted(scores, key=scores.get, reverse=True)
                fh.write(json.dumps({"tablet": r["tablet"], "section": si, "items": n, "months": [mo.name for mo in section], "scores": scores}) + "\n")
                print(
                    r["tablet"],
                    c["designation"],
                    c["museum_no"][:26],
                    f"sec{si} items={n} months={[mo.name for mo in section]}",
                    "top:",
                    [(y, round(scores[y] - scores[ranked[0]], 1)) for y in ranked[:4]],
                    flush=True,
                )


if __name__ == "__main__":
    main()
