"""List the matcher's pairs between Goal-Year or planetary texts and dated Diaries."""

import json
import re
import sys
from pathlib import Path

_PERIODS = {"jupiter": (71, 83), "venus": (8,), "mercury": (46,), "saturn": (59,), "mars": (79, 47), "moon": (18,)}


def _meta() -> dict[str, dict]:
    meta = {}
    for name in ("goal_year_texts", "adart5_texts"):
        for line in Path(f"data/{name}.jsonl").open():
            r = json.loads(line)
            c = r["catalogue"]
            m = re.search(r"SE (\d+)", c.get("goal_year") or "")
            meta[r["tablet"]] = {"kind": name[:6], "name": c["designation"], "museum": c.get("museum_no"),
                                 "goal": int(m.group(1)) if m and "?" not in c["goal_year"] else None,
                                 "date": c.get("goal_year") or c.get("date_of_origin")}
    for line in Path("data/diary_texts.jsonl").open():
        r = json.loads(line)
        meta[r["tablet"]] = {"kind": "diary", "name": r["designation"], "museum": r["museum_no"], "se": r["astro_year"] + 311}
    return meta


def main() -> None:
    meta = _meta()
    for line in Path(sys.argv[1]).open():
        p = json.loads(line)
        a, b = meta[p["a"]], meta[p["b"]]
        if (a["kind"] == "diary") == (b["kind"] == "diary"):
            continue
        d, o = (a, b) if a["kind"] == "diary" else (b, a)
        bodies = {w for c in p["chain"] for w in c.split() if w in _PERIODS} or {"moon"}
        note = ""
        if o.get("goal"):
            ok = any(o["goal"] - per == d["se"] for body in bodies for per in _PERIODS[body])
            note = f"goal SE {o['goal']} diff {o['goal'] - d['se']} {'OK' if ok else 'BAD'}"
        print(f"{p['score']:5.1f} n={len(p['chain'])} {o['name']} ({o['museum']}; {o['date']}) ~ {d['name']} SE {d['se']} | {note}")
        for c in p["chain"]:
            print("      ", c)


if __name__ == "__main__":
    main()
