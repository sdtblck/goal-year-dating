"""Tests that answer the red-team review: a null test, a test on held-out tablets, and counts of the search."""

import json
import re
import sys
from pathlib import Path

_LOW, _HIGH = 50, 260
_CLAIM = 5.0


def _margin(scores: dict[int, float]) -> tuple[int, float]:
    ranked = sorted(scores, key=lambda y: scores[y], reverse=True)
    return ranked[0], scores[ranked[0]] - scores[ranked[1]]


def main() -> None:
    rank_file = Path(sys.argv[1] if len(sys.argv) > 1 else "data/lunar_rank.jsonl")
    sample_file = Path(sys.argv[2] if len(sys.argv) > 2 else "data/lunar_subsample.txt")
    calibration = {line.split()[0] for line in Path("data/lunar_residuals.txt").read_text().splitlines()}
    catalogue = {}
    for line in Path("data/goal_year_texts.jsonl").read_text().splitlines():
        r = json.loads(line)
        catalogue[r["tablet"]] = r["catalogue"].get("goal_year") or "?"

    dated, undated = [], []
    for line in rank_file.read_text().splitlines():
        r = json.loads(line)
        scores = {int(y): s for y, s in r["scores"].items() if _LOW <= int(y) <= _HIGH}
        g = re.fullmatch(r"SE (\d+)", r["goal_year"] or "")
        if g:
            goal = 118 if r["tablet"] == "X600020" else int(g.group(1))
            dated.append((r["tablet"], goal, scores))
        else:
            undated.append((r["tablet"], r["museum"], r["goal_year"], scores))

    print("1. Search counts")
    plain = sum(bool(re.fullmatch(r"SE \d+", g)) for g in catalogue.values())
    print(f"   texts in the edition: {len(catalogue)}; with one plain goal year: {plain}; others: {len(catalogue) - plain}")
    print(f"   others with 4 or more readable intervals (scored): {len(undated)}")
    high = [(m, museum, goal, best) for _, museum, goal, s in undated for best, m in [_margin(s)] if m >= _CLAIM]
    for m, museum, goal, best in sorted(high, reverse=True):
        print(f"   margin {m:5.1f}  {museum:28s} catalogue: {goal!s:12s} best SE {best}")

    print("2. Dated whole tablets, all against held-out (not used for the calibration)")
    for label, rows in (("all", dated), ("held-out", [d for d in dated if d[0] not in calibration])):
        claims = [(best == goal) for _, goal, s in rows for best, m in [_margin(s)] if m >= _CLAIM]
        print(f"   {label}: {len(rows)} tablets; margin >= {_CLAIM}: {sum(claims)} right of {len(claims)}")

    print("3. Two-month pieces, all against held-out")
    pieces = [line.split() for line in sample_file.read_text().splitlines()]
    for label, rows in (("all", pieces), ("held-out", [p for p in pieces if p[0] not in calibration])):
        claims = [p for p in rows if float(p[3]) >= _CLAIM]
        print(
            f"   {label}: {len(rows)} pieces of {len({p[0] for p in rows})} tablets; margin >= {_CLAIM}: {sum(p[4] == 'True' for p in claims)} right of {len(claims)}, from {len({p[0] for p in claims})} tablets"
        )

    print("4. Null test: remove the true goal year (and the years next to it), then ask how often a wrong year wins with a large margin")
    for width in (0, 1):
        margins = []
        for tablet, goal, s in dated:
            wrong = {y: v for y, v in s.items() if abs(y - goal) > width}
            best, m = _margin(wrong)
            margins.append((m, tablet, goal, best))
        over = sorted(x for x in margins if x[0] >= _CLAIM)
        print(
            f"   true year ±{width} removed: {len(over)} of {len(margins)} tablets have a false margin >= {_CLAIM}; largest false margins: {[(round(m, 1), t, f'true {g}', f'best {b}') for m, t, g, b in sorted(margins, reverse=True)[:4]]}"
        )


if __name__ == "__main__":
    main()
