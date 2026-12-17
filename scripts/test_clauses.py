"""Test hand-read observation clauses of one fragment in each candidate year.

Input: a JSON file with a list of clauses. Each clause has "text", an observation sentence without
a month, and an optional "months" list. With no "months", every month of the year is tried, and
the clause agrees with a year if it agrees in one month. The pipeline's parser and sky tools do
each test.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np


def _day_variants(text: str) -> list[str]:
    """Return the clause itself, or one copy per third day of the month if it names no day."""
    if "night of the" in text.lower() or text.lower().startswith("the "):
        return [text]
    return [f"night of the {d}th , {text}" for d in range(4, 31, 3)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipeline", type=Path, required=True, help="Babylonian_Dating checkout")
    ap.add_argument("--clauses", type=Path, required=True)
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--show-se", type=int, nargs="*", default=[], help="also show these SE years")
    args = ap.parse_args()

    sys.path.insert(0, str(args.pipeline.resolve()))
    from tools import cal, statements

    years = np.array([int(y) for y in cal.candidate_years()])
    all_months = sorted(statements.MONTH_ORDER, key=statements.MONTH_ORDER.get)
    clauses = json.loads(args.clauses.read_text())
    agree = np.zeros((len(clauses), len(years)), dtype=bool)
    months_hit: list[dict[int, list[str]]] = []
    for i, clause in enumerate(clauses):
        hit: dict[int, list[str]] = {}
        for month in clause.get("months", all_months):
            for text in _day_variants(clause["text"]):
                sts = statements.extract(f"Month {month} , {text}")
                if len(sts) != 1:
                    raise ValueError(f"expected one statement, got {len(sts)}: {month} {text!r}")
                for j, year in enumerate(years):
                    if statements.check(sts[0], int(year), []).result == "agree":
                        agree[i, j] = True
                        if month not in hit.setdefault(int(year), []):
                            hit[int(year)].append(month)
        months_hit.append(hit)
        print(f"clause {i}: agrees in {agree[i].sum()} of {len(years)} years | {clause['text']}")
    total = agree.sum(axis=0)
    order = np.argsort(-total, kind="stable")[: args.top]
    order = np.concatenate([order, [j for j, y in enumerate(years) if int(y) + 311 in args.show_se]]).astype(int)
    print("\nyears with the most agreeing clauses (astronomical year, SE year, count, months per clause):")
    for j in order:
        year = int(years[j])
        months = ["/".join(months_hit[i].get(year, ["-"])) for i in range(len(clauses))]
        print(f"  {year:5d}  SE {year + 311:4d}  {total[j]}/{len(clauses)}  {months}")
    print("distribution of counts:", dict(zip(*np.unique(total, return_counts=True))))


if __name__ == "__main__":
    main()
