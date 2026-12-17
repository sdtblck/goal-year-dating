"""Print the matching passages, with the date of each text."""

import argparse
import json
from pathlib import Path

import pandas as pd


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", type=Path, required=True)
    ap.add_argument("--diaries", type=Path, required=True, help="tablets.parquet of the pipeline")
    ap.add_argument("--goal-year", type=Path, required=True)
    ap.add_argument("--volume5", type=Path, required=True)
    args = ap.parse_args()

    diaries = pd.read_parquet(args.diaries).set_index("tablet")
    goal = {json.loads(x)["tablet"]: json.loads(x)["catalogue"] for x in args.goal_year.open()}
    vol5 = {json.loads(x)["tablet"]: json.loads(x)["catalogue"] for x in args.volume5.open()}

    def label(t: str) -> str:
        if t in goal:
            return f"GY{goal[t]['designation'].split()[-1]}[{goal[t]['goal_year']}]"
        if t in vol5:
            return f"V{vol5[t]['designation'].split()[-1]}"
        return f"Diary[{diaries.ancient_year.get(t)}]"

    rows = sorted((json.loads(x) for x in args.pairs.open()), key=lambda r: -r["score"])
    for r in rows:
        print(f"{r['score']:5.1f} n={len(r['chain']):2d}  {label(r['a']):22s} p{r['a_passage']:<2d} ~ {label(r['b']):22s} p{r['b_passage']:<2d} | "
              + "; ".join(r["chain"])[:240])


if __name__ == "__main__":
    main()
