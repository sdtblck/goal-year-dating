"""Validate two-month pieces with a calibration that was fitted on other tablets (two-fold cross-fit)."""

import json
import random
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls

_LOW, _HIGH = 50, 260


def _fit(rows: list[list[str]]) -> tuple[dict[str, float], dict[str, float]]:
    """Return the offset (median residual) and the error size (robust standard deviation) of each kind."""
    offset, sigma = {}, {}
    for kind in ls._OFFSET:
        res = [float(r[4]) - float(r[5]) for r in rows if r[2].replace("_", " ") == kind]
        offset[kind] = statistics.median(res)
        sigma[kind] = 1.4826 * statistics.median(abs(x - offset[kind]) for x in res)
    return offset, sigma


def main() -> None:
    rows = [line.split() for line in Path("data/lunar_residuals.txt").read_text().splitlines()]
    tablets = sorted({r[0] for r in rows})
    folds = [set(tablets[0::2]), set(tablets[1::2])]
    full = _fit(rows)
    print("offsets in the program:", {k: v for k, v in ls._OFFSET.items()})
    print("offsets refitted, all :", {k: round(v, 2) for k, v in full[0].items()})
    t = ls.tables()
    rng = random.Random(0)
    pieces = []
    for line in Path("data/goal_year_texts.jsonl").read_text().splitlines():
        r = json.loads(line)
        g = re.fullmatch(r"SE (\d+)", r["catalogue"].get("goal_year") or "")
        if not g:
            continue
        goal = 118 if r["tablet"] == "X600020" else int(g.group(1))
        section = ls.largest_section(" ".join(x["translation"] for x in r["lines"] if x.get("translation")))
        if section is None or len(section) < 4:
            continue
        for i in rng.sample(range(len(section) - 1), min(4, len(section) - 1)):
            piece = section[i : i + 2]
            if sum(1 for mo in piece for it in mo.items if it.low >= 0) >= 6 and any(mo.name for mo in piece):
                pieces.append((r["tablet"], goal, piece))
    results = []
    for k, fold in enumerate(folds):
        # Calibrate on the other fold. Pieces of this fold, and of tablets in neither fold, are then independent of it.
        ls._OFFSET, ls._SIGMA = _fit([r for r in rows if r[0] not in fold])
        print(f"fold {k}: offsets", {a: round(b, 2) for a, b in ls._OFFSET.items()}, "sigmas", {a: round(b, 2) for a, b in ls._SIGMA.items()}, flush=True)
        for tablet, goal, piece in pieces:
            in_calibration = tablet in tablets and tablet not in fold
            if in_calibration or (tablet not in tablets and k == 1):
                continue
            scores = {y: s for y, s in ls.anchored_scores(piece, t).items() if _LOW <= y <= _HIGH}
            ranked = sorted(scores, key=lambda y: scores[y], reverse=True)
            results.append((tablet, scores[ranked[0]] - scores[ranked[1]], ranked[0] == goal))
    Path("data/lunar_crossfit.txt").write_text("".join(f"{t} {m:.2f} {r}\n" for t, m, r in results))
    for limit in (3.5, 5.0, 7.0):
        kept = [r for r in results if r[1] >= limit]
        print(f"pieces independent of their calibration: {len(results)}; margin >= {limit}: {sum(r[2] for r in kept)} right of {len(kept)}, from {len({r[0] for r in kept})} tablets")


if __name__ == "__main__":
    main()
