"""Tests of the Lunar Six reader and scorer."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lunar_six as ls

_TEXT = (
    "[ Mon ] th V , the 1st ( of which followed the 30th of the preceding month , sunset to moonset : ) 17° ; it was bright . "
    "The 12th , [ moonset to sunrise : ] 3° [ ... ] The 13th , sunrise to moonset : x° ; measured . "
    "The 14th , sunset to moonrise : 3° 20 '; I did not watch . ‘moonrise to sunset’ plus ‘sunset to moonrise’ : 16° 10 ' . "
    "Month VI , ( the 1st of which was identical with ) the 30th ( of the preceding month , sunset to moonset : ) 12+ [ x° ] ; "
    "The 12th , moonset to sunrise : 11° 30 '; measured ."
)


def test_read_months_names_lengths_and_values() -> None:
    (section,) = ls.read_months(_TEXT)
    assert [(mo.name, mo.previous_length) for mo in section] == [("V", 30), ("VI", 29)]
    first = [(it.kind, it.day, it.low, it.high) for it in section[0].items if it.low >= 0]
    assert first[0] == ("sunset to moonset", 1, 17.0, 17.0)
    assert first[1] == ("moonset to sunrise", 12, 3.0, 3.0 + 5 / 6)  # a break hides the minutes
    assert first[2][:2] == ("sunset to moonrise", 14) and abs(first[2][2] - (3 + 20 / 60)) < 1e-9
    assert len(first) == 3  # the lost value and the sum are not measurements


def test_day_of_previous_month_is_not_a_day_of_this_month() -> None:
    (section,) = ls.read_months(_TEXT)
    assert [it.day for it in section[1].items if it.low >= 0] == [12]


def test_new_year_heading_starts_a_section() -> None:
    text = "The 14th , moonset to sunrise : 5° . Year 12 . Month I , the 13th , moonset to sunrise : 4° ."
    assert [len(sec) for sec in ls.read_months(text)] == [1, 1]


def test_intervals_of_one_morning_add_up_to_the_daily_delay_of_the_moon() -> None:
    t = ls.tables()
    before, _ = ls.predicted("moonset to sunrise", t)
    after, _ = ls.predicted("sunrise to moonset", t)
    i = ls.index_of(-150, "I", t)
    assert i is not None
    delay = before[i + 14] + after[i + 15]  # moonset moves later by 8 to 20 degrees per day
    assert 8 < delay < 20


def test_dated_tablet_gets_its_year() -> None:
    # Lunar Six of the first two months of SE 176 as BM 34034 (ADART VI No. 69, goal year SE 194) gives them.
    text = (
        "Month III , the 1st ( of which followed the 30th ) sunset to moonset : 26° . The 14th , moonrise to sunset : 10° . "
        "The 14th , moonset to sunrise : 9° . The 15th , sunset to moonrise : 4° 20 ' . The 15th , sunrise to moonset : 5° 30 ' . "
        "The 27th , moonrise to sunrise : 20° 30 ' . Month IV , the 14th , moonrise to sunset : 12° 20 ' . "
        "The 14th , moonset to sunrise : 15° . The 15th , sunrise to moonset : 2° 20 ' . The 28th , moonrise to sunrise : 14° 20 ' ."
    )
    section = ls.largest_section(text)
    assert section is not None
    scores = {y: s for y, s in ls.anchored_scores(section, ls.tables()).items() if 50 <= y <= 260}
    assert max(scores, key=scores.get) == 194


def test_open_minutes_keep_the_readable_tens() -> None:
    (section,) = ls.read_months("Month VIII , the 1st , sunset to moonset : 13° 10+ [ x ' ] ; measured . The 13th , moonset to sunrise : 5° [ ... ]")
    first, second = section[0].items
    assert (first.low, first.high) == (13 + 10 / 60, 13 + 19 / 60)
    assert (second.low, second.high) == (5.0, 5 + 5 / 6)
