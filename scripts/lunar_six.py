"""Date a text from its lunar intervals (the "Lunar Six").

Babylonian scribes measured six time intervals each month, in degrees (1 degree is 4 minutes):
sunset to moonset on day 1, four intervals between the Moon and the Sun on the horizon near full
moon, and moonrise to sunrise on the last morning that the Moon was visible. This module computes
the six intervals at Babylon for each day from 626 BCE to 75 CE, reads the intervals of a text from
its English translation, and scores each possible start day of the first month of the text.
"""

import re
import sys
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.interpolate import CubicSpline

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT / "Babylonian_Dating"))
from tools import cal, sky

_LAT = np.radians(sky.BABYLON_LAT_DEG)
_LON = sky.BABYLON_LON_DEG
_SUN_ALT = -0.8333  # upper limb on the horizon, with refraction
_MOON_ALT = 0.125  # the same for the Moon, with its mean parallax
_KINDS = ("sunset to moonset", "moonset to sunrise", "sunrise to moonset", "moonrise to sunset", "sunset to moonrise", "moonrise to sunrise")
_EVENING = {"sunset to moonset", "moonrise to sunset", "sunset to moonrise"}
# Median and spread of the text value minus the computed value, from 12 well-dated Goal-Year Texts (550 values).
_OFFSET = {
    "sunset to moonset": -1.5,
    "moonset to sunrise": -1.4,
    "sunrise to moonset": 0.8,
    "moonrise to sunset": 0.95,
    "sunset to moonrise": -1.1,
    "moonrise to sunrise": -2.0,
}
_SIGMA = {
    "sunset to moonset": 1.7,
    "moonset to sunrise": 1.3,
    "sunrise to moonset": 1.15,
    "moonrise to sunset": 1.0,
    "sunset to moonrise": 1.4,
    "moonrise to sunrise": 2.0,
}
_OUTLIER = 0.08  # share of values that are scribal or reading errors
_RANGE = 30.0


class Item(NamedTuple):
    kind: str
    day: int | None
    night: bool  # the text says "night of the nth"
    low: float  # the value lies in [low, high]; a break can hide the minutes
    high: float


class Month(NamedTuple):
    name: str | None
    previous_length: int | None  # 29 or 30, from the remark on day 1
    items: list[Item]


def _splines() -> dict[str, CubicSpline]:
    e = sky._ephemeris()
    jd = e.jd.to_numpy()
    return {c: CubicSpline(jd, np.unwrap(np.radians(e[c].to_numpy())) if "lon" in c else np.radians(e[c].to_numpy())) for c in ("sun_lon_date", "sun_lat_date", "moon_lon_date", "moon_lat_date")}


def _hour_angle_gap(body: str, ut: np.ndarray, rising: bool, sp: dict[str, CubicSpline]) -> np.ndarray:
    """Degrees that the sky must still turn until the body is on the horizon."""
    year = 2000.0 + (ut - 2451545.0) / 365.25
    tt = ut + sky.delta_t_days(1.0 - year)
    t = (tt - 2451545.0) / 36525.0
    eps = np.radians(23.0 + 26.0 / 60.0 + (21.448 - 46.815 * t - 0.00059 * t**2 + 0.001813 * t**3) / 3600.0)
    lam, beta = sp[f"{body}_lon_date"](tt), sp[f"{body}_lat_date"](tt)
    ra = np.arctan2(np.sin(lam) * np.cos(eps) - np.tan(beta) * np.sin(eps), np.cos(lam))
    dec = np.arcsin(np.sin(beta) * np.cos(eps) + np.cos(beta) * np.sin(eps) * np.sin(lam))
    alt = np.radians(_SUN_ALT if body == "sun" else _MOON_ALT)
    h0 = np.degrees(np.arccos(np.clip((np.sin(alt) - np.sin(_LAT) * np.sin(dec)) / (np.cos(_LAT) * np.cos(dec)), -1, 1)))
    tu = (ut - 2451545.0) / 36525.0
    sidereal = 280.46061837 + 360.98564736629 * (ut - 2451545.0) + 0.000387933 * tu**2 + _LON
    hour_angle = sidereal - np.degrees(ra)
    return (((-h0 if rising else h0) - hour_angle + 180.0) % 360.0) - 180.0


def _event(body: str, guess: np.ndarray, rising: bool, sp: dict[str, CubicSpline]) -> np.ndarray:
    """Time (UT, Julian days) of the rising or setting nearest to the guess."""
    rate = 359.9 if body == "sun" else 347.8
    ut = guess.copy()
    for _ in range(7):
        ut = ut + _hour_angle_gap(body, ut, rising, sp) / rate
    return ut


class Tables(NamedTuple):
    first_day: int  # Julian day number (at noon) of index 0
    evening_set: np.ndarray  # moonset minus sunset, in degrees, on the evening of each civil day
    evening_rise: np.ndarray  # moonrise minus sunset
    morning_set: np.ndarray  # moonset minus sunrise
    morning_rise: np.ndarray  # moonrise minus sunrise


@lru_cache(maxsize=1)
def tables() -> Tables:
    """Compute the four signed intervals for each civil day of the ephemeris."""
    cache = _ROOT / "data" / "lunar_tables.npz"
    if cache.exists():
        z = np.load(cache)
        return Tables(int(z["first_day"]), z["evening_set"], z["evening_rise"], z["morning_set"], z["morning_rise"])
    sp = _splines()
    jd = sky._ephemeris().jd.to_numpy()
    days = np.arange(int(jd[0]) + 3, int(jd[-1]) - 3, dtype=float)
    noon = days - _LON / 360.0
    sunrise, sunset = _event("sun", noon - 0.25, True, sp), _event("sun", noon + 0.25, False, sp)
    t = Tables(
        int(days[0]),
        (_event("moon", sunset, False, sp) - sunset) * 360.0,
        (_event("moon", sunset, True, sp) - sunset) * 360.0,
        (_event("moon", sunrise, False, sp) - sunrise) * 360.0,
        (_event("moon", sunrise, True, sp) - sunrise) * 360.0,
    )
    np.savez(cache, **t._asdict())
    return t


def predicted(kind: str, t: Tables) -> tuple[np.ndarray, bool]:
    """Return the computed interval of one kind for each civil day, and whether it is an evening interval."""
    if kind == "sunset to moonset":
        return t.evening_set, True
    if kind == "moonrise to sunset":
        return -t.evening_rise, True
    if kind == "sunset to moonrise":
        return t.evening_rise, True
    if kind == "moonset to sunrise":
        return -t.morning_set, False
    if kind == "sunrise to moonset":
        return t.morning_set, False
    if kind == "moonrise to sunrise":
        return -t.morning_rise, False
    raise ValueError(kind)


_TOKEN = re.compile(
    r"(?P<year>\bYear\b)"
    r"|(?P<sum>\bplus\b)"
    r"|(?P<month>\b[Mm]onth\s+(?P<month_n>[IVX]+(?:\s*₂)?|\.\.\.|x)(?=(?P<rest>[^:°]{0,90})))"
    r"|(?P<day>\b(?P<night>[Nn]ight of the|[Tt]he)\s+(?P<day_n>[\dx+ ]{1,6}?)(?:st|nd|rd|th)\b)"
    rf"|(?P<lunar>(?P<kind>{'|'.join(_KINDS)})\s*:?\s*(?P<value>[^,;.]*))"
)
_VALUE = re.compile(r"^\s*(?P<deg>\d+)\s*°\s*(?P<open>~)?(?:(?P<min>\d+)\s*(?P<min_open>\+)?\s*x?\s*['’])?")
_STRIP = str.maketrans("", "", "[]⸢⸣<>?!()‘")


def read_months(text: str) -> list[list[Month]]:
    """Read the lunar intervals of a translation, as sections (split at "Year") of months."""
    # "13° 10+ [ x' ]": the tens of the minutes are readable and the units are lost.
    text = re.sub(r"(\d+\s*°)\s*(\d+)\s*\+\s*\[\s*x\s*['’]?", r"\1 \2+x' [", text.replace("{I}", "i"))
    text = re.sub(r"(\d+\s*°)\s*\[", r"\1~ [", text)
    text = re.sub(r"\s+", " ", text.translate(_STRIP))
    text = re.sub(r"\bM ?o ?n ?t ?h\b", "Month", text)  # a break inside the word
    skip_days_until = 0  # "the 30th of the preceding month" is not a day of this month
    sections: list[list[Month]] = [[Month(None, None, [])]]
    day: int | None = None
    night = False
    skip_sum = 0
    for m in _TOKEN.finditer(text):
        months = sections[-1]
        if m["year"]:
            sections.append([Month(None, None, [])])
            day = None
        elif m["sum"]:
            skip_sum = 1
        elif m["month"]:
            rest = m["rest"]
            length = 29 if "identical" in rest else 30 if "followed" in rest else None
            name = re.sub(r"\s+", "", m["month_n"])
            months.append(Month(name if name[0] in "IVX" else None, length, []))
            day = 1 if length else None
            night = False
            skip_days_until = m.end() + len(rest) if length else 0
        elif m["day"] and m.start() < skip_days_until:
            continue
        elif m["day"]:
            digits = m["day_n"].replace(" ", "")
            day = int(digits) if digits.isdigit() and 1 <= int(digits) <= 30 else None
            night = m["night"].lower().startswith("night")
        elif m["lunar"]:
            if skip_sum:
                skip_sum = 0
                continue
            v = _VALUE.match(m["value"])
            kind = m["kind"]
            previous = months[-1].items[-1] if months[-1].items else None
            day_goes_back = previous is not None and day is not None and previous.day is not None and day < previous.day - 5
            if previous is not None and (kind == "sunset to moonset" or day_goes_back):
                months.append(Month(None, None, []))  # a new month whose name is lost
            if v is None:
                months[-1].items.append(Item(kind, day, night, -1.0, -1.0))  # value lost; keeps the order
                continue
            low = float(v["deg"])
            if v["open"]:
                high = low + 5 / 6
            elif v["min"]:
                low += int(v["min"]) / 60.0
                high = low + (9 / 60 if v["min_open"] else 0.0)
            else:
                high = low
            months[-1].items.append(Item(kind, 1 if kind == "sunset to moonset" else day, night, low, high))
    return [[mo for mo in sec if mo.items] for sec in sections if any(mo.items for mo in sec)]


def _log_likelihood(residual: np.ndarray, sigma: float) -> np.ndarray:
    gauss = np.exp(-0.5 * (residual / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))
    return np.log((1 - _OUTLIER) * gauss + _OUTLIER / _RANGE)


def month_scores(month: Month, t: Tables) -> np.ndarray:
    """Log-likelihood of the month's intervals, for each civil day as the evening that begins day 1."""
    n = len(t.evening_set)
    total = np.zeros(n)
    for item in month.items:
        if item.low < 0:
            continue
        pred, evening = predicted(item.kind, t)
        pred = pred + _OFFSET[item.kind]
        if item.kind == "sunset to moonset":
            offsets = [0]
        elif item.day is None:
            offsets = list(range(25, 30)) if item.kind == "moonrise to sunrise" else list(range(11, 18))
        else:
            offsets = [item.day - 1 if evening else item.day]
        best = np.full(n, -np.inf)
        for off in offsets:
            shifted = np.full(n, np.nan)
            shifted[: n - off] = pred[off:]
            residual = np.where(shifted < item.low, item.low - shifted, np.where(shifted > item.high, shifted - item.high, 0.0))
            best = np.fmax(best, _log_likelihood(residual, _SIGMA[item.kind]))
        total += np.where(np.isfinite(best), best, np.log(_OUTLIER / _RANGE)) - (np.log(len(offsets)) if len(offsets) > 1 else 0.0)
    can_start = np.zeros(n, dtype=bool)
    can_start[month_starts(t)] = True
    return np.where(can_start, total, -1e9)


_ORDER = ["I", "II", "III", "IV", "V", "VI", "VI₂", "VII", "VIII", "IX", "X", "XI", "XII", "XII₂"]


def _gap(a: Month, b: Month) -> int | None:
    """Number of lunations from month a to month b; None if b does not follow a in one year."""
    if a.name is None or b.name is None:
        return 1
    i, j = _ORDER.index(a.name), _ORDER.index(b.name)
    if j <= i:
        return None
    return sum(1 for k in range(i + 1, j + 1) if "₂" not in _ORDER[k] or k == j)


def chains(section: list[Month]) -> list[list[Month]]:
    """Split a section where the month names do not ascend."""
    out = [[section[0]]]
    for a, b in zip(section, section[1:]):
        if _gap(a, b) is None:
            out.append([b])
        else:
            out[-1].append(b)
    return out


def chain_scores(months: list[Month], t: Tables) -> np.ndarray:
    """Best log-likelihood of a chain of months, for each civil day as the evening that begins the first month."""
    n = len(t.evening_set)
    best = month_scores(months[-1], t)
    for i in range(len(months) - 2, -1, -1):
        nxt = months[i + 1]
        gap = _gap(months[i], nxt) or 1
        lengths = range(29 * gap, 30 * gap + 1) if gap > 1 else [x for x in (29, 30) if nxt.previous_length in (None, x)]
        options = []
        for length in lengths:
            moved = np.full(n, -1e9)
            moved[: n - length] = best[length:]
            options.append(moved)
        best = month_scores(months[i], t) + np.maximum.reduce(options)
    return best


def month_starts(t: Tables) -> np.ndarray:
    """Indices of civil days whose evening can begin a month: the new crescent sets 6 to 32 degrees after the Sun."""
    lag = t.evening_set
    previous = np.roll(lag, 1)
    return np.flatnonzero((lag > 6) & (lag < 32) & ((previous < 14) | (previous > 200) | (previous < 0)))


def index_of(year_astro: int, month: str, t: Tables) -> int | None:
    """Index of the evening that begins a Babylonian month in the standard calendar tables."""
    start = cal.month_start_jd(year_astro, month)
    return None if start is None else int(round(start + 0.5)) - 1 - t.first_day


class Start(NamedTuple):
    year_astro: int
    month: str
    shift: int  # days from the start in the calendar tables


@lru_cache(maxsize=1)
def _calendar_index() -> tuple[np.ndarray, list[tuple[int, str]]]:
    t = tables()
    rows = []
    for year in cal.candidate_years():
        for name in _ORDER:
            i = index_of(int(year), name.replace("₂", "2"), t)
            if i is not None:
                rows.append((i, int(year), name))
    rows.sort()
    return np.array([r[0] for r in rows]), [(r[1], r[2]) for r in rows]


def name_start(index: int, tolerance: int = 2) -> Start | None:
    """Babylonian year and month whose tabulated start is nearest to a civil day index."""
    idx, names = _calendar_index()
    k = int(np.argmin(np.abs(idx - index)))
    if abs(int(idx[k]) - index) > tolerance:
        return None
    return Start(names[k][0], names[k][1], index - int(idx[k]))


def lunations(scores: np.ndarray) -> list[tuple[float, int]]:
    """Best score of each lunation, highest first, as (score, civil day index)."""
    order = np.argsort(scores)[::-1]
    out: list[tuple[float, int]] = []
    for i in order[:400]:
        if scores[i] < -1e8:
            break
        if all(abs(int(i) - j) > 3 for _, j in out):
            out.append((float(scores[i]), int(i)))
    return out


_SAROS_DAYS = 6585  # 223 months; the lunar data of a goal-year month come from 223 months before it


def goal_year_scores(chain: list[Month], t: Tables) -> dict[int, float]:
    """Best log-likelihood of a chain for each goal year (Seleucid Era)."""
    scores = chain_scores(chain, t)
    out: dict[int, float] = {}
    for i in month_starts(t):
        if scores[i] < -1e8:
            continue
        start = name_start(int(i) + _SAROS_DAYS, tolerance=3)
        if start is not None:
            year = start.year_astro + 311
            out[year] = max(out.get(year, -1e9), float(scores[i]))
    return out


def largest_chain(text: str) -> list[Month] | None:
    """The chain of months with the most readable intervals, or None if the text has no intervals."""
    all_chains = [c for sec in read_months(text) for c in chains(sec)]
    count = lambda c: sum(1 for mo in c for it in mo.items if it.low >= 0)
    best = max(all_chains, key=count, default=None)
    return best if best and count(best) else None


def _month_positions(section: list[Month], year_astro: int, positions: dict[tuple[int, str], int]) -> list[list[int]]:
    """Possible positions in the list of all lunations of each month of a section, if its names are those of one year.

    A month without a name can be any lunation between its named neighbours that keeps the order.
    """
    named = [positions.get((year_astro, mo.name)) if mo.name else None for mo in section]
    out: list[list[int]] = []
    for i, mo in enumerate(section):
        if mo.name:
            out.append([] if named[i] is None else [named[i]])
            continue
        before = next((j for j in range(i - 1, -1, -1) if named[j] is not None), None)
        after = next((j for j in range(i + 1, len(section)) if named[j] is not None), None)
        if before is not None and after is not None:
            out.append(list(range(named[before] + (i - before), named[after] - (after - i) + 1)))
        elif before is not None:
            out.append([named[before] + (i - before)])
        elif after is not None:
            out.append([named[after] - (after - i)])
        else:
            out.append([])
    return out


def anchored_scores(section: list[Month], t: Tables, direct: bool = False) -> dict[int, float]:
    """Log-likelihood of a section for each goal year (Seleucid Era), with the month names as anchors.

    The data of a goal-year month come from 223 months before it. The month names of the text are
    either those of the goal year or those of the source year, so the function tries both.
    """
    idx, names = _calendar_index()
    positions = {key: k for k, key in enumerate(names)}
    per_month = [month_scores(mo, t) if any(it.low >= 0 for it in mo.items) else None for mo in section]
    n = len(t.evening_set)
    n_items = [sum(1 for it in mo.items if it.low >= 0) for mo in section]
    out: dict[int, float] = {}
    for year in cal.candidate_years():
        year = int(year)
        best = -1e9
        # direct: the text holds the data of its own year (a Lunar Six tablet), so the result is that year
        for name_year, back in ((year, 0),) if direct else ((year, 223), (year - 18, 0)):
            total = 0.0
            for k, (scores, options) in enumerate(zip(per_month, _month_positions(section, name_year, positions))):
                if scores is None:
                    continue
                starts = [int(idx[pos - back]) + d for pos in options if 0 <= pos - back < len(idx) for d in (-2, -1, 0, 1, 2)]
                fit = max((float(scores[i]) for i in starts if 0 <= i < n), default=-1e9)
                # no month of this name in the year, or no possible start: count each interval as an error
                total += max(fit, float(np.log(_OUTLIER / _RANGE)) * n_items[k])
            best = max(best, total)
        out[year + 311] = best
    return out


def largest_section(text: str) -> list[Month] | None:
    """The section with the most readable intervals, or None if the text has none."""
    count = lambda sec: sum(1 for mo in sec for it in mo.items if it.low >= 0)
    best = max(read_months(text), key=count, default=None)
    return best if best and count(best) else None
