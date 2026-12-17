"""Write the interval-by-interval fit of each lunar candidate to a JSON file, for the report."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls

_CLAIMS = {"X600142": 158, "X600165": 255, "X600117": 97, "X600132": 146, "X600166": 166}


def main() -> None:
    t = ls.tables()
    idx, names = ls._calendar_index()
    positions = {key: k for k, key in enumerate(names)}
    out = {}
    with Path("data/goal_year_texts.jsonl").open() as fh:
        records = [json.loads(line) for line in fh]
    for r in records:
        goal = _CLAIMS.get(r["tablet"])
        if goal is None:
            continue
        section = ls.largest_section(" ".join(x["translation"] for x in r["lines"] if x.get("translation")))
        assert section is not None
        rows = []
        for mo, options in zip(section, ls._month_positions(section, goal - 311, positions), strict=True):
            scores = ls.month_scores(mo, t)
            i0, pos = max(((int(idx[q - 223]) + d, q) for q in options for d in (-2, -1, 0, 1, 2)), key=lambda x: scores[x[0]])
            source = names[pos - 223]
            for it in mo.items:
                if it.low < 0 or (it.day is None and it.kind != "sunset to moonset"):
                    continue
                pred, evening = ls.predicted(it.kind, t)
                k = i0 if it.kind == "sunset to moonset" else i0 + (it.day - 1 if evening else it.day)
                rows.append({"month": mo.name or "(lost)", "source": f"SE {source[0] + 311} {source[1]}", "day": 1 if it.kind == "sunset to moonset" else it.day,
                             "kind": it.kind, "low": it.low, "high": it.high, "computed": round(float(pred[k] + ls._OFFSET[it.kind]), 1)})
        out[r["tablet"]] = {"museum": r["catalogue"]["museum_no"], "goal": goal, "rows": rows}
    Path("data/lunar_evidence.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for k, v in out.items():
        diffs = [abs(x["low"] - x["computed"]) for x in v["rows"]]
        print(k, v["museum"], len(diffs), "intervals; within 2 degrees:", sum(d <= 2 for d in diffs), "; within 3:", sum(d <= 3 for d in diffs))


if __name__ == "__main__":
    main()
