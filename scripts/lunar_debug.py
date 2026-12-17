"""Print each lunar interval of a text next to the computed value at a given start."""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls


def main() -> None:
    tablet, se_year = sys.argv[1], int(sys.argv[2])
    t = ls.tables()
    for name in ("goal_year_texts", "adart5_texts", "diary_texts"):
        for line in Path(f"data/{name}.jsonl").open():
            r = json.loads(line)
            if r["tablet"] != tablet:
                continue
            text = " ".join(x["translation"] for x in r["lines"] if x.get("translation"))
            for si, sec in enumerate(ls.read_months(text)):
                print("section", si)
                for mo in sec:
                    i0 = ls.index_of(se_year - 311, mo.name.replace("₂", "2"), t) if mo.name else None
                    print(" month", mo.name, mo.previous_length, "start lag", None if i0 is None else np.round(t.evening_set[i0 - 1 : i0 + 2], 1))
                    for it in mo.items:
                        if i0 is None or it.low < 0 or it.day is None:
                            print("    ", it)
                            continue
                        pred, evening = ls.predicted(it.kind, t)
                        row = [round(float(pred[i0 + it.day + d]), 1) for d in (-2, -1, 0, 1)]
                        print(f"     {it.kind:19s} day {it.day:2d} night={it.night!s:5} value {it.low:5.2f}  computed at day-2..day+1: {row}")


if __name__ == "__main__":
    main()
