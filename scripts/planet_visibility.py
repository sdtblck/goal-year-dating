"""Print the morning and evening visibility of a planet for each day of a Babylonian year."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Babylonian_Dating"))
from tools import cal

_LAT = np.radians(32.55)
_EPS = np.radians(23.7)
_EPHEMERIS = (
    Path(__file__).resolve().parent.parent
    / "Babylonian_Dating/data/physical/ephemeris.parquet"
)


def _semi_arc_and_ra(lon: np.ndarray, lat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    lam, bet = np.radians(lon), np.radians(lat)
    dec = np.arcsin(
        np.sin(bet) * np.cos(_EPS) + np.cos(bet) * np.sin(_EPS) * np.sin(lam)
    )
    ra = np.arctan2(
        np.sin(lam) * np.cos(_EPS) - np.tan(bet) * np.sin(_EPS), np.cos(lam)
    )
    return np.degrees(np.arccos(-np.tan(_LAT) * np.tan(dec))), np.degrees(ra)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("planet")
    ap.add_argument("se_year", type=int)
    ap.add_argument(
        "--min", type=float, default=11.0, help="smallest interval (degrees) to print"
    )
    args = ap.parse_args()

    eph = pd.read_parquet(_EPHEMERIS).set_index("jd")
    year = args.se_year - 311
    starts = [(m, cal.month_start_jd(year, m)) for m in range(1, 14)]
    starts = [(m, jd) for m, jd in starts if jd is not None]
    for i, (m, jd0) in enumerate(starts):
        end = starts[i + 1][1] if i + 1 < len(starts) else jd0 + 30
        for day in range(1, round(end - jd0) + 1):
            row = eph.loc[np.floor(jd0) + day - 1]
            arc_p, ra_p = _semi_arc_and_ra(
                row[f"{args.planet}_lon_date"], row[f"{args.planet}_lat_date"]
            )
            arc_s, ra_s = _semi_arc_and_ra(row["sun_lon_date"], row["sun_lat_date"])
            d_ra = (ra_p - ra_s + 180) % 360 - 180
            morning = (
                -d_ra + arc_p - arc_s
            )  # planet rises this many degrees before the Sun
            evening = (
                d_ra + arc_p - arc_s
            )  # planet sets this many degrees after the Sun
            if max(morning, evening) >= args.min or day == 1:
                lon = row[f"{args.planet}_lon_date"]
                print(
                    f"month {m:2d} day {day:2d}  lon {lon:6.1f}  rise before Sun {morning:6.1f}  set after Sun {evening:6.1f}"
                )


if __name__ == "__main__":
    main()
