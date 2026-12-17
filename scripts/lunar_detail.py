"""Print each interval of a text's largest lunar section with the computed value, for one goal year."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls


def main() -> None:
    tablet, goal = sys.argv[1], int(sys.argv[2])
    t = ls.tables()
    idx, names = ls._calendar_index()
    positions = {key: k for k, key in enumerate(names)}
    for name in ("goal_year_texts", "adart5_texts"):
        for line in Path(f"data/{name}.jsonl").open():
            r = json.loads(line)
            if r["tablet"] != tablet:
                continue
            section = ls.largest_section(" ".join(x["translation"] for x in r["lines"] if x.get("translation")))
            for label, name_year, back in (("names of the goal year", goal - 311, 223), ("names of the source year", goal - 311 - 18, 0)):
                print(label)
                for mo, options in zip(section, ls._month_positions(section, name_year, positions)):
                    if not options:
                        print("  month", mo.name, "not in this year")
                        continue
                    scores = ls.month_scores(mo, t)
                    i0, pos = max(((int(idx[q - back]) + d, q) for q in options for d in (-2, -1, 0, 1, 2)), key=lambda x: scores[x[0]])
                    src = names[pos - back]
                    print(
                        f"  month {mo.name} (prev {mo.previous_length}) = source SE {src[0] + 311} {src[1]}, start shift {i0 - int(idx[pos - back])}, score {scores[i0]:.1f}, crescent lag {t.evening_set[i0]:.1f}"
                    )
                    for it in mo.items:
                        if it.low < 0:
                            continue
                        pred, evening = ls.predicted(it.kind, t)
                        pred = pred + ls._OFFSET[it.kind]
                        if it.kind == "sunset to moonset":
                            k = i0
                        elif it.day is None:
                            print(f"      {it.kind:19s} day ?  text {it.low:5.2f}")
                            continue
                        else:
                            k = i0 + (it.day - 1 if evening else it.day)
                        value = f"{it.low:5.2f}" if it.high == it.low else f"{it.low:5.2f}..{it.high:5.2f}"
                        print(f"      {it.kind:19s} day {it.day:2d} text {value}  computed {pred[k]:6.2f}  diff {it.low - pred[k]:6.2f}")


if __name__ == "__main__":
    main()
