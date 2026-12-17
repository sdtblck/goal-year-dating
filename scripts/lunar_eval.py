"""Score the lunar sections of Goal-Year Texts and compare the best year with the catalogue."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls


def main() -> None:
    t = ls.tables()
    for line in Path(sys.argv[1]).open():
        r = json.loads(line)
        c = r["catalogue"]
        g = re.search(r"SE (\d+)", c.get("goal_year") or "")
        goal = int(g.group(1)) if g and "?" not in c["goal_year"] else None
        text = " ".join(x["translation"] for x in r["lines"] if x.get("translation"))
        for si, sec in enumerate(ls.read_months(text)):
            for chain in ls.chains(sec):
                n = sum(1 for mo in chain for it in mo.items if it.low >= 0)
                if n < 6:
                    continue
                top = ls.lunations(ls.chain_scores(chain, t))
                if len(top) < 2:
                    continue
                # The lunar data of a goal-year month come from 223 months (6585.32 days) before it.
                start = ls.name_start(top[0][1] + 6585, tolerance=3)
                se = start.year_astro + 311 if start else None
                names = [mo.name for mo in chain]
                verdict = "" if goal is None else ("OK" if se == goal else "WRONG")
                name_ok = "" if start is None or names[0] is None else ("name-ok" if start.month == names[0] else "name-differs")
                print(
                    f"{r['tablet']} {c['designation']:11s} {c['museum_no'][:22]:22s} goal={c.get('goal_year')!s:12s} sec{si} items={n:2d} months={len(chain):2d} "
                    f"margin={top[0][0] - top[1][0]:6.1f} per_item={top[0][0] / n:5.2f} => goal SE {se} {start.month if start else '?'} "
                    f"(text: {names[0]}..{names[-1]}) {name_ok} {verdict}",
                    flush=True,
                )


if __name__ == "__main__":
    main()
