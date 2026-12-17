"""Rank candidate goal years for each Goal-Year Text (ADART VI) from its astronomy.

A Goal-Year Text collects observations from earlier years. Each planet paragraph lies a fixed
number of years before the goal year. This script tests each parsed clause in the year
`goal year - period`, with the parser and the sky tools of the Babylonian_Dating pipeline.
It reads no stated year number: a "Year" heading only splits the text into segments.
"""

import argparse
import json
import re
import sys
from dataclasses import dataclass
from multiprocessing import Pool
from pathlib import Path

import numpy as np

# Years between a paragraph and the goal year (Hunger, ADART VI, introduction).
_PERIOD_PHENOMENA = {"jupiter": 71, "venus": 8, "mercury": 46, "saturn": 59, "mars": 79}
_PERIOD_STAR_PASSING = {"jupiter": 83, "mars": 47}
_PERIOD_ECLIPSE = 18
# A paragraph can begin in the year before its nominal year or run into the next one.
_SEGMENT_SHIFTS = (-1, 0, 1)
_GOAL_YEARS = np.arange(-400, 51)
_SE_EPOCH = 311  # Seleucid Era year n begins in astronomical year n - 311
_YEAR_HEADING = re.compile(r"\bYear\b")
_EXACT_GOAL_YEAR = re.compile(r"^SE (\d+)$")


@dataclass
class _Clause:
    segment: int
    period: int
    agrees: np.ndarray  # per pipeline candidate year
    weight: float


def _period(st) -> int | None:
    if st.kind == "eclipse":
        return _PERIOD_ECLIPSE
    if st.kind == "appulse" and st.planet in _PERIOD_STAR_PASSING:
        return _PERIOD_STAR_PASSING[st.planet]
    return _PERIOD_PHENOMENA.get(st.planet)


def _segments(text: str) -> list[str]:
    starts = [0] + [m.start() for m in _YEAR_HEADING.finditer(text)] + [len(text)]
    return [text[a:b] for a, b in zip(starts, starts[1:]) if text[a:b].strip()]


def _clauses(text: str, statements, years: np.ndarray) -> list[_Clause]:
    out = []
    for segment, part in enumerate(_segments(text)):
        for st in statements.extract(part):
            period = _period(st)
            if period is None or st.omitted:
                continue
            results = [statements.check(st, int(y), []).result for y in years]
            agrees = np.array([r == "agree" for r in results])
            testable = sum(r != "untestable" for r in results)
            if not agrees.any():
                continue
            out.append(_Clause(segment, period, agrees, -np.log2(agrees.sum() / testable)))
    return out


def _scores(clauses: list[_Clause], years: np.ndarray) -> np.ndarray:
    """Return the score of each goal year: the weights of agreeing clauses, best shift per segment."""
    first = int(years[0])
    total = np.zeros(len(_GOAL_YEARS))
    for segment in {c.segment for c in clauses}:
        by_shift = np.zeros((len(_SEGMENT_SHIFTS), len(_GOAL_YEARS)))
        for c in (c for c in clauses if c.segment == segment):
            for i, shift in enumerate(_SEGMENT_SHIFTS):
                idx = _GOAL_YEARS - c.period + shift - first
                ok = (idx >= 0) & (idx < len(years))
                by_shift[i, ok] += c.weight * c.agrees[idx[ok]]
        total += by_shift.max(axis=0)
    return total


def _date_one(record: dict) -> dict:
    from tools import cal, statements

    years = np.array([int(y) for y in cal.candidate_years()])
    text = "\n".join(line["translation"] for line in record["lines"] if line["translation"])
    clauses = _clauses(text, statements, years)
    scores = _scores(clauses, years)
    order = np.argsort(-scores, kind="stable")
    result = {
        "tablet": record["tablet"],
        "museum_no": record["catalogue"]["museum_no"],
        "catalogue_goal_year": record["catalogue"]["goal_year"],
        "n_clauses": len(clauses),
        "bits": round(float(sum(c.weight for c in clauses)), 2),
        "top_goal_years": [int(_GOAL_YEARS[i]) for i in order[:5]],
        "top_scores": [round(float(scores[i]), 2) for i in order[:5]],
    }
    exact = _EXACT_GOAL_YEAR.match(record["catalogue"]["goal_year"])
    if exact:
        true_year = int(exact.group(1)) - _SE_EPOCH
        true_score = scores[_GOAL_YEARS == true_year][0]
        result |= {
            "true_goal_year": true_year,
            "true_score": round(float(true_score), 2),
            "rank": int((scores > true_score).sum()) + 1,
            "tied_or_better": int((scores >= true_score).sum()),
        }
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipeline", type=Path, required=True, help="Babylonian_Dating checkout")
    ap.add_argument("--texts", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()

    sys.path.insert(0, str(args.pipeline.resolve()))
    records = [json.loads(line) for line in args.texts.open()]
    with Pool(args.workers) as pool, args.out.open("w") as fh:
        for i, result in enumerate(pool.imap(_date_one, records), 1):
            fh.write(json.dumps(result, ensure_ascii=False) + "\n")
            if i % 20 == 0:
                print(i, len(records), flush=True)


if __name__ == "__main__":
    main()
