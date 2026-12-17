"""Find passages that copy the same observations in two texts of the Babylonian astronomical corpus.

Goal-Year Texts and planetary texts copy observations from the Astronomical Diaries, and several
copies of one Goal-Year Text can exist. A fragment that repeats a chain of observations of a dated
passage gets a date from it. The script reads the English translations. An observation is a lunar
interval ("moonset to sunrise: 12°"), a star passing ("2 cubits above α Leonis"), or a first or
last appearance in a zodiac sign. Two observations agree only if no stated field differs.
"""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

_SIGNS = "Aries|Taurus|Gemini|Cancer|Leo|Virgo|Libra|Scorpius|Scorpio|Sagittarius|Capricorn|Aquarius|Pisces"
_LUNAR = "sunset to moonset|moonset to sunrise|moonrise to sunset|sunrise to moonset|sunset to moonrise|moonrise to sunrise"
_DIST = r"(?:\d+\s*)?(?:\d\s*[⁄/]\s*\d\s*)?(?:cubits?|fingers?)(?:\s+\d+\s+fingers?)?"
_TOKEN = re.compile(
    r"(?P<year>\bYear\b)"
    r"|(?P<month>\bMonth\s+(?P<month_n>[IVX]+(?:\s*₂)?))"
    r"|(?P<day>\b(?:[Nn]ight of the|[Tt]he|[Aa]round the)\s+(?P<day_n>\d{1,2})(?:st|nd|rd|th)\b)"
    r"|(?P<body>\b(?:Jupiter|Venus|Mercury|Saturn|Mars|moon)\b)"
    rf"|(?P<lunar>(?P<lunar_kind>{_LUNAR})[\s:)]*(?P<lunar_degrees>\d+°)(?P<lunar_open>~)?(?:\s*(?P<lunar_minutes>\d+)\s*')?)"
    rf"|(?P<pass>(?:(?P<dist>{_DIST})\s+)?(?P<rel>above|below|in front of|behind)\s+(?P<star>[α-ωϑϱ]\s*[A-Z][a-z]+))"
    rf"|(?P<app>(?P<app_kind>first|last) appearance(?: in the (?P<app_side>east|west))?"
    rf"(?: in (?:the (?:end|beginning) of )?(?P<app_sign>{_SIGNS}))?)"
)
_NOISE = str.maketrans("", "", "[]⸢⸣<>?!")
# A number of degrees that a break follows may have lost its minutes.
_OPEN_VALUE = re.compile(r"(\d+°)(?:\s*\d+\+)?\s*\[")
_SKIP_COST = 0.5


class Observation(NamedTuple):
    kind: str  # "moonset to sunrise", "pass above", "first appearance"
    what: str  # the value in degrees, the star, or the zodiac sign
    month: str | None
    day: int | None
    body: str | None = None
    dist: str | None = None
    side: str | None = None
    minutes: str | None = None  # of a lunar interval; None if a break follows the degrees


class Passage(NamedTuple):
    text_id: str
    index: int  # position among the "Year" sections of the text
    observations: list[Observation]


def passages(text_id: str, text: str) -> list[Passage]:
    """Split a translation at each "Year" heading and read the observations of each part."""
    text = re.sub(r"\s+", " ", _OPEN_VALUE.sub(r"\1~ [", text).translate(_NOISE))
    out = [Passage(text_id, 0, [])]
    month = day = body = None
    for m in _TOKEN.finditer(text):
        if m["year"]:
            out.append(Passage(text_id, len(out), []))
            month = day = body = None
        elif m["month"]:
            month, day = re.sub(r"\s+", "", m["month_n"]), None
        elif m["day"]:
            day = int(m["day_n"])
        elif m["body"]:
            body = m["body"].lower()
        elif m["lunar"]:
            minutes = None if m["lunar_open"] else (m["lunar_minutes"] or "0")
            out[-1].observations.append(Observation(m["lunar_kind"], m["lunar_degrees"], month, day, minutes=minutes))
        elif m["pass"]:
            dist = m["dist"] and re.sub(r"\s+|s\b", "", m["dist"]).replace("/", "⁄")
            star = re.sub(r"\s+", " ", m["star"]).replace("ϑ", "θ").replace("ϱ", "ρ")
            out[-1].observations.append(Observation(f"pass {m['rel']}", star, month, day, body, dist))
        elif m["app_sign"]:
            sign = m["app_sign"].replace("Scorpio", "Scorpius")
            out[-1].observations.append(Observation(f"{m['app_kind']} appearance", sign, month, day, body, None, m["app_side"]))
    return [p for p in out if p.observations]


def _differ(x: str | int | None, y: str | int | None) -> bool:
    return x is not None and y is not None and x != y


def _agreement(a: Observation, b: Observation) -> float:
    """Return a score for two observations that agree, and zero if a stated field differs."""
    if (a.kind, a.what) != (b.kind, b.what):
        return 0.0
    if any(_differ(getattr(a, f), getattr(b, f)) for f in ("month", "day", "body", "dist", "side", "minutes")):
        return 0.0
    score = 2.0 + 3.0 * (a.minutes is not None and b.minutes is not None)
    score += 2.0 * (a.month is not None and b.month is not None)
    score += (1.5 if "moon" in a.kind else 3.5) * (a.day is not None and b.day is not None)
    score += 3.0 * (a.dist is not None and b.dist is not None)
    return score


def _best_chain(a: list[Observation], b: list[Observation]) -> tuple[float, list[Observation]]:
    """Return the best local alignment of two observation lists: its score and the agreeing observations of a."""
    score = [[0.0] * (len(b) + 1) for _ in range(len(a) + 1)]
    best, end = 0.0, (0, 0)
    for i, x in enumerate(a, 1):
        for j, y in enumerate(b, 1):
            agree = _agreement(x, y)
            value = max(0.0, score[i - 1][j] - _SKIP_COST, score[i][j - 1] - _SKIP_COST)
            if agree:
                value = max(value, score[i - 1][j - 1] + agree)
            score[i][j] = value
            if value > best:
                best, end = value, (i, j)
    chain, (i, j) = [], end
    while i and j and score[i][j] > 0:
        agree = _agreement(a[i - 1], b[j - 1])
        if agree and score[i][j] == score[i - 1][j - 1] + agree:
            chain.append(a[i - 1])
            i, j = i - 1, j - 1
        elif score[i][j] == score[i - 1][j] - _SKIP_COST:
            i -= 1
        else:
            j -= 1
    return best, chain[::-1]


def _load(path: Path) -> dict[str, str]:
    texts = {}
    for line in path.open():
        r = json.loads(line)
        texts[r["tablet"]] = " ".join(x["translation"] for x in r["lines"] if x.get("translation"))
    return texts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--texts", type=Path, nargs="+", required=True, help="jsonl files of texts")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--min-score", type=float, default=12.0)
    ap.add_argument("--min-chain", type=int, default=3, help="least number of agreeing observations")
    args = ap.parse_args()

    all_passages: list[Passage] = []
    for path in args.texts:
        for text_id, text in _load(path).items():
            all_passages += passages(text_id, text)
    by_key: dict[tuple[str, str], set[int]] = defaultdict(set)
    for i, p in enumerate(all_passages):
        for o in p.observations:
            by_key[(o.kind, o.what)].add(i)

    n = 0
    with args.out.open("w") as fh:
        for i, a in enumerate(all_passages):
            shared: dict[int, int] = defaultdict(int)
            for key in {(o.kind, o.what) for o in a.observations}:
                for j in by_key[key]:
                    shared[j] += 1
            for j, count in shared.items():
                b = all_passages[j]
                if j <= i or b.text_id == a.text_id or count < args.min_chain:
                    continue
                score, chain = _best_chain(a.observations, b.observations)
                if score >= args.min_score and len(chain) >= args.min_chain:
                    fh.write(json.dumps({
                        "a": a.text_id, "a_passage": a.index, "b": b.text_id, "b_passage": b.index,
                        "score": score, "chain": [" ".join(str(f) for f in o if f is not None) for o in chain],
                    }, ensure_ascii=False) + "\n")
                    n += 1
    print(len(all_passages), "passages,", sum(len(p.observations) for p in all_passages), "observations,", n, "pairs")


if __name__ == "__main__":
    main()
