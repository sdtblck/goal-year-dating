"""Print each line of a fragment next to the lines of another text that share its numbers or stars."""

import argparse
import json
import re
from pathlib import Path

_FEATURE = re.compile(r"\d+°(?:\s*\d+\s*')?|(?:\d+\s*)?(?:\d\s*[⁄/]\s*\d\s*)?(?:cubits?|fingers?)|[α-ωϑϱ]\s*[A-Z][a-z]+")
_NOISE = str.maketrans("", "", "[]⸢⸣<>?!")


def _features(line: str) -> set[str]:
    return {re.sub(r"\s+|s\b", "", f).replace("/", "⁄") for f in _FEATURE.findall(line.translate(_NOISE))}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--texts", type=Path, nargs="+", required=True)
    ap.add_argument("--fragment", required=True)
    ap.add_argument("--other", required=True)
    args = ap.parse_args()

    texts = {}
    for path in args.texts:
        for line in path.open():
            r = json.loads(line)
            texts[r["tablet"]] = r
    for key in (args.fragment, args.other):
        c = texts[key].get("catalogue", {})
        print(f"{key}: {c.get('designation')} | {c.get('museum_no')} | {c.get('accession_no')} | goal year {c.get('goal_year')}")
    other = [(x["label"], x["translation"], _features(x["translation"])) for x in texts[args.other]["lines"]]
    last = -1
    for x in texts[args.fragment]["lines"]:
        feats = _features(x["translation"])
        print(f"\n  {x['label']:9s} {x['translation'][:230]}")
        hits = [(len(feats & f), i) for i, (_, _, f) in enumerate(other) if feats & f]
        for n, i in sorted(hits, key=lambda h: (-h[0], abs(h[1] - last - 1)))[:2]:
            if n == max(h[0] for h in hits):
                print(f"      = {other[i][0]:9s} {other[i][1][:230]}")
                last = i


if __name__ == "__main__":
    main()
