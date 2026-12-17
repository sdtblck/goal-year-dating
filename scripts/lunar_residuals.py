"""Collect the residuals (text value minus computed value) of well-dated lunar sections."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls


def trace(chain: list[ls.Month], start: int, t: ls.Tables) -> list[int]:
    """Start index of each month of a chain, for the best path that begins at start."""
    tails = [ls.chain_scores(chain[i:], t) for i in range(len(chain))]
    out = [start]
    for i in range(1, len(chain)):
        gap = ls._gap(chain[i - 1], chain[i]) or 1
        lengths = range(29 * gap, 30 * gap + 1) if gap > 1 else [x for x in (29, 30) if chain[i].previous_length in (None, x)]
        out.append(max((out[-1] + n for n in lengths), key=lambda k: tails[i][k]))
    return out


def main() -> None:
    t = ls.tables()
    wanted = set(sys.argv[2:])
    for line in Path(sys.argv[1]).open():
        r = json.loads(line)
        if r["tablet"] not in wanted:
            continue
        text = " ".join(x["translation"] for x in r["lines"] if x.get("translation"))
        for sec in ls.read_months(text):
            for chain in ls.chains(sec):
                if sum(1 for mo in chain for it in mo.items if it.low >= 0) < 30:
                    continue
                top = ls.lunations(ls.chain_scores(chain, t))
                for mo, i0 in zip(chain, trace(chain, top[0][1], t)):
                    for it in mo.items:
                        if it.low < 0 or it.day is None or it.high != it.low:
                            continue
                        pred, evening = ls.predicted(it.kind, t)
                        k = i0 + (0 if it.kind == "sunset to moonset" else it.day - 1 if evening else it.day)
                        print(
                            r["tablet"],
                            mo.name,
                            it.kind.replace(" ", "_"),
                            it.day,
                            it.low,
                            round(float(pred[k]), 2),
                            round(float(pred[k - 1]), 2),
                            round(float(pred[k + 1]), 2),
                        )


if __name__ == "__main__":
    main()
