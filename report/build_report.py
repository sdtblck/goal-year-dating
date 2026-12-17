"""Build the illustrated report as one HTML file. Run from the report folder."""

import base64
import json
import re
from html import escape
from pathlib import Path

_IMG = Path("../images/small")
_REPO = "https://github.com/sdtblck/goal-year-dating"

_FRAGMENTS = [
    {
        "title": "BM 34675 (No. 132): Mars, goal year SE 168",
        "photos": [
            ("ebl_BM.34675.jpg", "Fragment BM 34675"),
            ("ebl_BM.34044.jpg", "Dated tablet BM 34044 (No. 48), goal year SE 168"),
        ],
        "other": "Dated tablets (SE 168)",
        "rows": [
            ("4 cubits [below] α Arietis", "No. 50: 4 cubits [...] Arietis"),
            (
                "1 cubit [below] η Tauri",
                "No. 50: Month XII, night of the 2nd, Mars was 1 cubit 4 fingers below η Tauri",
            ),
            (
                "Night of the 22nd, first part of the night, Mars was [...] above α Tauri",
                "No. 50: Night of the 22nd?, first part of the night, Mars was [...] above [α Tauri]",
            ),
            (
                "Night of the 12th, first part of the night, Mars was 1 1/2 cubits below β Tauri",
                "No. 48: Month XII₂, night of the 12th, first part of the night, Mars was 1 1/2 cubits below β Tauri",
            ),
            (
                "Mars was 2 1/2 cubits above ζ Tauri. Month XII was intercalary.",
                "Not preserved",
            ),
        ],
        "note": "The distance below η Tauri differs: 1 cubit against 1 cubit 4 fingers. The last line of the fragment adds an observation that the dated tablets have lost.",
    },
    {
        "title": "BM 45877 (No. 166): Venus, goal year SE 118",
        "photos": [
            ("ebl_BM.45877.jpg", "Fragment BM 45877"),
            ("ebl_BM.32222.jpg", "Dated tablet BM 32222 (No. 20), goal year SE 118"),
        ],
        "other": "Dated tablet BM 32222 (No. 20)",
        "rows": [
            (
                "3 1/2 cubits below α Geminorum. Night of the xth",
                "3 1/2 cubits below α Geminorum. Night of the 21st",
            ),
            ("2/3 cubit [...] Cancri", "Venus was 2/3 cubit above δ Cancri"),
            (
                "2/3 cubit above α Leonis. Night of the 22+[x]th",
                "2/3 cubit above α Leonis. Night of the 28th",
            ),
            (
                "[...] 1/2 cubit. Month V, night of the 11th",
                "1 1/2 cubits below γ Virginis. Month V, night of the 12th?",
            ),
            (
                "2 cubits. Night of the 10th",
                "2 1/2 cubits below α Librae. Night of the 10th",
            ),
            (
                "Venus' [first appearance] in the east in Libra",
                "Month VIII, the 7th, Venus' first appearance in the east in Libra",
            ),
        ],
        "note": "Two details differ: night 11 against night 12 (the edition marks the 12 as uncertain), and 2 cubits against 2 1/2 cubits.",
    },
    {
        "title": "BM 46103 (No. 170): Moon, goal year SE 168",
        "photos": [
            ("ebl_BM.46103.jpg", "Fragment BM 46103"),
            ("ebl_BM.34595.jpg", "Dated tablet BM 34595 (No. 49), goal year SE 168"),
        ],
        "other": "Dated tablet BM 34595 (No. 49)",
        "rows": [
            (
                "The 14th, sunrise to moonset: 6° 40'; I did not watch",
                "[...] sunrise to moonset: 6° 40'; I did not watch",
            ),
            (
                "The 27th, [moonrise to sunrise:] 17° 30'",
                "The 27th, moonrise to sunrise: 17° 30'",
            ),
            (
                "Month XII, the 1st (which followed the 30th): 24° [...]",
                "Month XII, the 1st (which followed the 30th): 24°? 10'",
            ),
            ("The 12th: 6° 20+[x]'", "The 12th, moonset to sunrise: 6° 50'"),
            ("The 13th: 8°", "The 13th, moonrise to sunset: 8°"),
            ("The 13th: 5° [...]", "The 13th, sunrise to moonset: 5° 50'"),
        ],
        "note": "Ten lines agree in order, with no conflict. The table shows six of them.",
    },
    {
        "title": "BM 34906 (No. 135): Moon, goal year SE 91",
        "photos": [("ebl_BM.34906.jpg", "Fragment BM 34906")],
        "other": "Dated tablet BM 34625+ (No. 7)",
        "rows": [
            ("[...] 8° 20'", "The 16th, sunset to moonrise: 8° 20'"),
            (
                "[The 2]7th: 18°; measured (despite) clouds",
                "The 27th: 18°; measured (despite) clouds",
            ),
            (
                "Month IX?, the 1st (which followed the 30th): 22°?",
                "Month IX, the 1st (which followed the 30th): 22°",
            ),
            (
                "[The 1]3th, moonrise to sunset: 6° 30'; measured",
                "[The xth,] moonrise to sunset: 6° 30'; measured",
            ),
            ("[Month X?]: 17°", "Month X: 17°"),
        ],
        "note": "Eight lines agree in order, with no conflict. No photo of the dated tablet was available.",
    },
    {
        "title": "CBS 717 (No. 176): Moon, goal year SE 158",
        "photos": [("P258171-photo.jpg", "Fragment CBS 717")],
        "other": "Dated tablet BM 34932+ (No. 45)",
        "rows": [
            (
                "moonrise to sunset: 10°; measured",
                "The 14th, moonrise to sunset: 10°; measured",
            ),
            ("moonset to sunrise: 8°?; measured", "The 14th, moonset to sunrise: 8°"),
            ("sunset to moonrise: 2°; measured", "The 15th, sunset to moonrise: 2°"),
            (
                "sunrise to moonset: 8°; measured",
                "The 15th, sunrise to moonset: 8°; measured",
            ),
            (
                "Month IX?: the 11th, the 12th, the 13th, the 14th",
                "[Month IX]: the 11th, the 12th, the 13th, the 14th",
            ),
        ],
        "note": "No photo of the dated tablet was available.",
    },
    {
        "title": "BM 35168 (No. 139): Moon, goal year SE 129, probable",
        "photos": [
            ("ebl_BM.35168.jpg", "Fragment BM 35168"),
            ("ebl_BM.45786.jpg", "Dated tablet BM 45786+ (No. 27), goal year SE 129"),
        ],
        "other": "Dated tablet BM 45786+ (No. 27)",
        "rows": [
            (
                "The 15th, sunset [to moonrise:] 15°",
                "[The 1]6th, sunset to moonrise: 15°",
            ),
            ("The 26th: 15°", "The 26th?, moonrise to sunrise: 15°"),
            (
                "Month II (the 1st was identical with the 30th): 11°",
                "Month II (the 1st was identical with the 30th), sunset to moonset: 11°?",
            ),
            (
                "The 10+[x]th, moonset to sunrise: 5° 30'",
                "The 13th, moonset to sunrise: 5°? 30'?",
            ),
        ],
        "note": "The day in the first row differs: the 15th against the 16th. For this reason the result is only probable.",
    },
]

_SUMMARY_ROWS = [
    (
        "BM 34675 (No. 132)",
        "BM 34044 (No. 48), BM 34615 (No. 50)",
        "SE 168",
        "Mars, SE 121",
        "5 star passings in order; one distance differs",
    ),
    (
        "BM 45877 (No. 166)",
        "BM 32222 (No. 20)",
        "SE 118",
        "Venus, SE 110",
        "6 observations in order; one distance differs",
    ),
    (
        "BM 46103 (No. 170)",
        "BM 34595 (No. 49)",
        "SE 168",
        "Moon, SE 150",
        "10 lines in order; no conflict",
    ),
    (
        "BM 34906 (No. 135)",
        "BM 34625+ (No. 7)",
        "SE 91",
        "Moon, SE 73",
        "8 lines in order; no conflict",
    ),
    (
        "CBS 717 (No. 176)",
        "BM 34932+ (No. 45)",
        "SE 158",
        "Moon, SE 140",
        "4 values in order, and the same days in a later month",
    ),
    (
        "BM 35168 (No. 139)",
        "BM 45786+ (No. 27)",
        "SE 129, probable",
        "Moon, SE 111",
        "4 values in order; one day differs",
    ),
]

_LUNAR = [
    (
        "X600142",
        "BM 35223 (No. 140): goal year SE 158",
        "ebl_BM.35223.jpg",
        "Margin 11.3. The text has two remarks on month length, and both agree with the computed months.",
    ),
    (
        "X600165",
        "BM 45609 (No. 163): goal year SE 255",
        "ebl_BM.45609.jpg",
        "Margin 8.7. SE 255 is the best of all 701 years, not only of SE 50 to 260. Five of six remarks on month length agree. The fragment has a month XII₂, and the source year SE 237 had one. The second-best year, SE 69, is earlier than every dated Goal-Year Text. The Mercury lines agree weakly with the computed sky of SE 209, which is 46 years before SE 255. The edition has one other text for SE 255, the small fragment BM 42148 (No. 94). We found no proof that the two are copies or parts of one tablet.",
    ),
    (
        "X600117",
        "BM 34132 (No. 115): goal year SE 97",
        "ebl_BM.34132.jpg",
        "Margin 5.7. The name of the first month is lost; the second is month IV.",
    ),
    (
        "X600132",
        "BM 34631 (No. 130): goal year SE 146",
        "ebl_BM.34631.jpg",
        "Margin 5.3. All three remarks on month length agree. Most planet lines of the same fragment agree, and one conflicts: see below.",
    ),
    (
        "X600166",
        "BM 45815 (No. 164): goal year SE 166",
        "ebl_BM.45815.jpg",
        "Margin 5.2. The one bad value (month XI, day 16) is on a line that the editor marks as a scribal error. One day earlier it fits.",
    ),
]

_LUNAR_SUMMARY = [
    ("BM 35223 (No. 140)", "SE 158", "8 of 8", "11.3", "2 of 2 month lengths", "dated"),
    ("BM 45609 (No. 163)", "SE 255", "29 of 35", "8.7", "5 of 6 month lengths", "dated"),
    ("BM 34132 (No. 115)", "SE 97", "8 of 8", "5.7", "1 of 1 month length", "probable"),
    (
        "BM 34631 (No. 130)",
        "SE 146",
        "9 of 9",
        "5.3",
        "3 of 3 month lengths; the Saturn lines agree; of three Mars lines, two agree and one conflicts",
        "probable",
    ),
    ("BM 45815 (No. 164)", "SE 166", "9 of 10", "5.2", "2 of 3 month lengths", "probable"),
]

_HUBER = [
    ("BM 35390", "246 to 244 BC", "The same three years"),
    ("BM 55554", "591 to 580 BC", "The same: columns at 591, 590, 581 and 580 BC"),
    ("BM 34583 + 35698", "371 BC?", "The same, in first place"),
    ("BM 35044", "309 BC?", "The same, in first place"),
    ("BM 50753", "552 BC?", "Second place, 0.3 behind the first"),
    ("BM 55558", "444 BC?", "Fourth place"),
    ("BM 34810", "291 BC?", "Not in the first five"),
]

_GALLERY = [
    ("X600165", "ebl_BM.45609.jpg", "BM 45609", 255),
    ("X600142", "ebl_BM.35223.jpg", "BM 35223", 158),
    ("X600117", "ebl_BM.34132.jpg", "BM 34132", 97),
    ("X600132", "ebl_BM.34631.jpg", "BM 34631", 146),
    ("X600166", "ebl_BM.45815.jpg", "BM 45815", 166),
]


def _bc(se: int) -> str:
    return f"{312 - se}/{311 - se} BC"


def _with_bc(text: str) -> str:
    """Add the years BC after each Seleucid Era year in the text."""
    return re.sub(r"SE (\d+)", lambda m: f"SE {m.group(1)} ({_bc(int(m.group(1)))})", text)


def _table(head: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    cells = "".join(f"<th>{escape(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in row) + "</tr>" for row in rows)
    return f"<table><tr>{cells}</tr>{body}</table>"


def _photo(name: str, caption: str) -> str:
    return f'<div><img data-img="{name}" alt="{escape(caption)}" loading="lazy"><div>{escape(caption)}</div></div>'


def _figure(number: int, title: str, element_id: str, explain: str) -> str:
    return f'<figure><figcaption><span>Figure {number}</span>{escape(title)}</figcaption><div id="{element_id}"></div><p class="explain">{escape(explain)}</p></figure>'


def _gallery() -> str:
    cards = "".join(
        f'<div class="card" data-fragment="{tablet}" role="button" tabindex="0"><img data-img="{photo}" alt="The fragment {museum}, all sides">'
        f"<div><b>{museum}</b>goal year SE&nbsp;{goal}<br><span>{_bc(goal)}</span></div></div>"
        for tablet, photo, museum, goal in _GALLERY
    )
    return f'<div class="gallery">{cards}</div>'


def _copy(f: dict) -> str:
    kind = "pair" if len(f["photos"]) == 2 else "single"
    photos = "".join(_photo(name, caption) for name, caption in f["photos"])
    return (
        f'<div class="copy"><h3>{escape(f["title"])}</h3><div class="{kind}">{photos}</div><p class="note">{escape(f["note"])}</p>'
        f"<details><summary>Compare the lines</summary>{_table(('Fragment', f['other']), f['rows'])}</details></div>"
    )


def _degrees(low: float, high: float) -> str:
    def one(v: float) -> str:
        whole, minutes = int(v), round((v - int(v)) * 60)
        return f"{whole}° {minutes}'" if minutes else f"{whole}°"

    return one(low) if high == low else f"{one(low)} or a little more"


def _lunar(evidence: dict) -> str:
    parts = []
    for tablet, title, _, note in _LUNAR:
        rows = [(f"{r['month']}, day {r['day']}", r["kind"], _degrees(r["low"], r["high"]), f"{r['computed']:.1f}°", f"{r['low'] - r['computed']:+.1f}°") for r in evidence[tablet]["rows"]]
        source = evidence[tablet]["rows"][0]["source"].rsplit(" ", 1)[0]
        parts.append(
            f'<div class="copy"><h3>{escape(title)}</h3><p class="note">{escape(note)} The scribes observed these intervals in {escape(source)}.</p>'
            f"<details><summary>All intervals of this fragment</summary>" + _table(("Month and day in the text", "Interval", "Tablet", "Computed", "Difference"), rows) + "</details></div>"
        )
    return "".join(parts)


def _images() -> dict[str, str]:
    return {p.name: "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode() for p in sorted(_IMG.glob("*.jpg"))}


def main() -> None:
    evidence = json.loads(Path("../data/lunar_evidence.json").read_text())
    data = Path("../data/lunar_figures.json").read_text()
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dating Babylonian sky records from the Moon</title><style>{Path("page.css").read_text()}</style></head><body><main>
<h1>Dating Babylonian sky records from the Moon</h1>
<p class="dek">We dated seven undated fragments of Babylonian Goal-Year Texts: two from their Moon measurements and five from copies. We propose a probable year for four more.</p>
<p class="meta">17 December 2026 · draft</p>
<p class="preface">An AI system (Claude) did this analysis and wrote this report, with direction from a person (<a href="transcript.html">transcript</a>). A second AI system (Codex) then searched for faults, and we changed the report after its review. Nobody examined the tablets. No specialist has reviewed the results. Corrections are welcome.</p>

<h2>Summary</h2>
<p class="lead">We dated seven Babylonian tablet fragments that the catalogues list as undated. We propose a probable year for four more.</p>
<ul>
<li><b>Two dated and three probable, from the Moon.</b> Each fragment records time intervals between the Moon and the Sun on the horizon. We computed these intervals for each day of seven centuries. For BM 35223 and BM 45609, we found one year that fits much better than every other year, in each test that we made. We call these two fragments dated. For three more fragments, the best year has a smaller lead, and we call these dates probable.</li>
<li><b>Five dated and one probable, from copies.</b> Each fragment repeats a passage of a tablet that has a year. For one fragment, a day number differs, and we call that date probable.</li>
</ul>
<p>The lunar method is not new. Huber and Steele published a method of this kind in 2007 for other tablets. Steele wrote then that he hoped someone would apply it to the undated Goal-Year Texts. We found no publication that did so.</p>
{_gallery()}
<p class="gallery-note">The five fragments with a year from the Moon. Select a photo to enlarge it. Select a name to see the evidence. Photos: © The Trustees of the British Museum.</p>

<h2>Background</h2>
<p>Scholars in Babylon recorded the sky night by night for about 700 years. They wrote on clay tablets in cuneiform script. Most of the tablets are now in the British Museum (museum numbers that start with BM), and most are broken.</p>
<p>The scholars knew that the sky repeats. Venus returns to almost the same place on the same date after about 8 years. Jupiter does so after about 71 or 83 years, Mercury after 46, Saturn after 59, and Mars after 47 or 79. The Moon repeats its pattern after 223 months, which is about 18 years.</p>
<p>They used this to predict. To prepare for a coming year, a scribe copied the old observations that would repeat in that year onto one tablet. The coming year is the <b>goal year</b>, and the tablet is a <b>Goal-Year Text</b>. A text for goal year G has Venus observations from 8 years before G, Moon observations from 18 years before G, and so on.</p>
<p>The standard edition (Hunger and Sachs, 2006) has 180 Goal-Year Texts. For 84 of them the goal year is lost, because the part of the tablet that named the years is broken off. To date a fragment means to find its goal year. When we know the goal year, we also know the year of each observation on the fragment. A scribe probably wrote the tablet shortly before its goal year, but a later copy is possible.</p>
<p>The scribes counted years in the Seleucid Era (SE). SE&nbsp;1 began in spring 311 BC. A Babylonian year began in spring, so each SE year covers parts of two of our years. For example, SE&nbsp;255 ran from spring 57 BC to spring 56 BC. This report gives both: SE&nbsp;255 (57/56 BC).</p>

<h2>What the scribes measured</h2>
<p>Six times each month, the scribes measured how long the Moon and the Sun were apart on the horizon. The unit is the time degree: 1° is 4 minutes. Scholars call these intervals the Lunar Six.</p>
{_figure(1, "The six intervals of the Moon", "fig-six", "Select an interval. The drawing shows the Sun and the Moon at the start of the interval. Both move from east to west. The thick line is the part of the path that the scribe timed.")}
<p>These intervals change from month to month in a pattern that does not repeat exactly. So a list of intervals works like a fingerprint of its year. Most undated fragments hold such lines.</p>

<h2>The method</h2>
<ol>
<li><b>Compute.</b> A program computes the six intervals at Babylon for each day from 626 BC to AD 75.</li>
<li><b>Compare.</b> For each candidate goal year, the program compares the intervals on the fragment with the computed intervals. The Moon data for a goal-year month come from 223 months earlier, which is about 18 years.</li>
<li><b>Score.</b> The program gives each year a score. The score is high when the fit is close. The program allows for scribal errors: a few bad values do not ruin a year.</li>
</ol>
<p>The <b>margin</b> is the score of the best year minus the score of the second-best year. A large margin means that one year is alone at the top. We searched the goal years SE&nbsp;50 to 260 (262 to 51 BC). The dated Goal-Year Texts have goal years SE&nbsp;75 to 256 (237 to 55 BC).</p>
{_figure(2, "Try a year", "fig-explorer", "Each bar is one candidate goal year, and a higher bar is a better fit. The figure cuts off bars that are more than 30 below the best year. In the lower chart, each dot is one interval of the fragment. A dot on the diagonal means that the tablet and the computation agree. For some fragments the second-best year also looks close. The program separates them with the score, which weighs each difference.")}

<h2>Does the method work?</h2>
<p>We tested it on the tablets that have a known goal year.</p>
<ul>
<li><b>Accuracy of the computation.</b> The computed intervals agree with the Babylonian values to about 1.0° to 1.5°. About 5 to 8 of each 100 values are outliers.</li>
<li><b>Whole tablets.</b> For each dated tablet with a margin of 5 or more, the program found the known goal year: 23 of 23. Of these, 11 tablets had no part in the calibration of the program.</li>
<li><b>Small pieces.</b> We cut two-month pieces from the dated tablets, to imitate fragments. With a margin of 5 or more, the program found the right year for 17 of 17 pieces. With a margin of 3.5 to 5, it found a wrong year for 3 of 12.</li>
<li><b>Small pieces, stricter test.</b> The program has six calibration values, which we fitted on twelve large dated tablets. Most of the 17 pieces come from those tablets. So we repeated the test with a calibration from other tablets only. With a margin of 5 or more, the program then found the right year for 25 of 27 pieces. With a margin of 7 or more, it was right for 12 of 12.</li>
</ul>
<p>We chose the limits after we saw these tests, so the tests are not a clean measure of the error rate. Our reading is this: a margin of 7 or more is strong evidence, and a margin of 5 to 7 on a small fragment is wrong about one time in ten.</p>
{_figure(3, "We trust a result only when the margin is large", "fig-validation", "Each dot is one tablet, or one piece of a tablet, with a known goal year. Move the slider to change the smallest margin that counts as a claim. Faded dots are below that margin. In the stricter test, the calibration of the program comes from other tablets than the piece.")}
<p><b>A wrong year can also have a large margin.</b> The Moon intervals almost repeat after 54 years, which is three times 223 months. For the large dated tablets, the second-best year is usually 53 or 54 years from the true year. We removed the true year from the candidates of each dated tablet. For 17 of 47 tablets, a wrong year then won with a margin of 5 or more. So the margin protects only when the true year is among the candidates. If the true goal year of a fragment is outside the range that we searched, the program can give a wrong year with confidence.</p>
<p><b>Agreement with published work.</b> Two published results gave us further tests.</p>
<ul>
<li>Gray and Steele (2009) found that early Goal-Year Texts list the Moon data under the month names of the goal year, and that later texts use the month names of the year of observation. Our program tries both conventions. Its choice agrees with their paper for all eleven tablets that we tested.</li>
<li>Huber and Steele (2007) dated seven Lunar Six tablets of other kinds. Our program gives the same first choice for four of them, and a different first choice for three. They marked five of their seven dates as uncertain, and all three differences are among those five.</li>
</ul>
{_table(("Tablet", "Huber and Steele (2007)", "This method"), _HUBER)}

<h2>Results: two fragments dated from the Moon, and three probable</h2>
<p>"No." is the number of the text in the edition. "Intervals that fit" counts the readable intervals, with a known day, that are within 3° of the computed value. The scribes also noted whether a month had 29 or 30 days. The program does not read these notes, so we use them as a separate check. "Strength" is our judgement after the tests in this report.</p>
{_table(("Fragment", "Goal year", "Intervals that fit", "Margin", "Separate checks", "Strength"), _LUNAR_SUMMARY)}
<p><b>Two dated fragments.</b> For BM 35223 and BM 45609, the program ranked the same year first in each variant of the error model that we tried. This includes a variant with no calibration at all, where the margins are 9.1 and 6.3.</p>
<p><b>Three probable dates.</b> For BM 34132, BM 34631 and BM 45815, the margins are 5.2 to 5.7, from 8 to 10 intervals. These dates depend on the calibration. With no calibration at all, the program still ranks the year of BM 34132 first, but with a margin of 1.5. It ranks the year of BM 45815 second, and the year of BM 34631 third.</p>
<p><b>How many fragments we searched.</b> The edition has 94 texts without one certain goal year. Of these, 34 have four or more readable intervals, and the program scored them. Seven have a margin of 5 or more: the five in the table, one that the copies also date (BM 46103), and one where the editor already proposed the same year (BM 35587).</p>
<p>With the same method, we confirmed a goal year that the editor marked as uncertain: SE 150 for BM 35587 (margin 13.9).</p>
{_lunar(evidence)}
<div class="copy"><h3>The planet lines of BM 34631</h3>
<p>BM 34631 also has Saturn and Mars lines. For a Goal-Year Text for SE 146, a scribe copied Saturn observations from SE 87, and Mars observations from SE 67 and SE 99.</p>
<ul>
<li><b>Saturn, SE 87: agrees.</b> The text has Saturn's first appearance in Scorpius on month VIII day 10, and a station above the star α Scorpii near month XII day 8. The computed Saturn is in Scorpius on the first date, and close to α Scorpii on the second.</li>
<li><b>Mars, SE 67: agrees.</b> The text has a station behind the star γ Virginis, and Mars' rising at sunset near month XI day 18. The computed Mars stops east of γ Virginis in month X, and is opposite the Sun near month XI day 21.</li>
<li><b>Mars, SE 99: one conflict.</b> The text has Mars below the star α Geminorum on month III day 16. The computed Mars is there one month later. We have no explanation.</li>
</ul></div>

<h2>Six more fragments, dated from copies</h2>
<p>Scribes made several copies of each Goal-Year Text. A program compared the observations in all 180 texts and searched for chains of identical observations. We then read each candidate line by line. Six fragments passed, and twelve candidates failed.</p>
<p>A shared passage points to one goal year, because each kind of observation enters a Goal-Year Text at one fixed distance. Moon intervals of one year appear only in the text for the goal year 18 years later, Venus observations 8 years later, and Mars star passings 47 years later.</p>
{_table(("Fragment", "Repeats a passage of", "Goal year", "Passage", "Agreement"), _SUMMARY_ROWS)}
<p>Each photo shows all sides of one tablet. Select a photo to enlarge it. The compared lines are Hunger's English translation, and square brackets mark broken clay.</p>
{"".join(_copy(f) for f in _FRAGMENTS)}
<div class="copy"><p>Two checks support these matches. Between two dated tablets, all 4 chains of four or more identical Moon lines join tablets with the same goal year. For BM 34675, the five Mars observations fit the computed sky in only 5 of 701 years, and one of them is the expected year, SE 121.</p>
<p>With the lunar method, we confirmed one of the six (BM 46103, margin 5.7). We could not confirm BM 34906: four of its intervals fit only if the restored day numbers are one day later.</p></div>

<h2>Review by a second AI system</h2>
<p>We gave the report, the data and the code to Codex, an AI system from another company, and asked it to find faults. It returned 24 findings. We tested the main ones and changed the report.</p>
<ul>
<li><b>The tests used the calibration tablets.</b> True. We added the stricter test, and the count changed from 17 of 17 to 25 of 27.</li>
<li><b>A model with this much freedom can fit a wrong year.</b> True. We added the test without the true year, and found the 54-year repeat.</li>
<li><b>Three dates stand on few intervals and small margins.</b> True. We now call them probable.</li>
<li><b>The program lost part of some broken values.</b> True. For a value such as "13° 10+[x]'", the program kept the degrees but lost the readable minutes. We corrected this and computed the results again. The largest change in a margin of the five fragments is 0.1.</li>
<li><b>The Mars conflict in BM 34631 weakens that date.</b> True. The results table now states the conflict.</li>
<li><b>A specialist may already know these dates.</b> Possible. We cannot exclude it.</li>
</ul>

<h2>Is this new?</h2>
<p>We searched the literature and three catalogues: the online edition (ORACC), the Electronic Babylonian Library (eBL) and the Cuneiform Digital Library Initiative (CDLI). None gives a year for any of the eleven fragments. The eBL describes the British Museum fragments as "not datable".</p>
<p>We read Huber and Steele (2007), Gray and Steele (2008 and 2009), Gray's thesis (2009), Steele's and Horowitz's reviews of the edition, and Brack-Bernsen (2020). We did not read Huber and Britton (2007) or the printed commentary of the edition. Our computation tools come from Pinheiro and others (2026), who dated Astronomical Diaries. That work does not cover Goal-Year Texts.</p>

<h2>Limits</h2>
<ul>
<li>We used the English translations of the online edition, not the tablets.</li>
<li>The search can have missed printed work.</li>
<li>The range SE&nbsp;50 to 260 is an assumption. Without it, BM 35223 and BM 34132 have close competitors centuries earlier. If a true goal year is outside the range, the program can give a wrong year with a large margin.</li>
<li>The tests are small, the pieces from one tablet are not independent, and we chose the limits after we saw the results. The three probable dates can be wrong.</li>
<li>The score allows some freedom: two conventions for the month names, a month start up to two days from the computed start, and free placement of months with a lost name. This freedom can help a wrong year.</li>
<li>The margin is a difference of scores in our model. It is not a probability.</li>
<li>Each goal year from a copy depends on the goal year of the dated tablet. Three of the six copies differ from the dated tablet in one or two details.</li>
</ul>

<h2>Code and transcript</h2>
<p>The code and the result files are at <a href="{_REPO}">{_REPO.removeprefix("https://")}</a>.</p>
<p>The <a href="transcript.html">transcript of the session</a> shows each message and each command that produced this report. Private details are removed.</p>

<h2>Sources</h2>
<ul class="sources">
<li>Texts: Astronomical Diaries Digital on ORACC (CC0), after H. Hunger and A. Sachs, <i>Astronomical Diaries and Related Texts from Babylonia</i>, vols. V (2001) and VI (2006).</li>
<li>Positions of the Sun, Moon and planets, and the calendar: L. Carrit Delgado Pinheiro and others, "Automated, auditable dating of the Babylonian Astronomical Diaries with language models and astronomical tools", arXiv:2610.34297 (2026).</li>
<li>Earlier method: P. J. Huber and J. M. Steele, "Babylonian Lunar Six Tablets", SCIAMVS 8 (2007), 3–36.</li>
<li>The proposal: J. M. Steele, review of ADART VI, Aestimatio 4 (2007), 144–147.</li>
<li>Month names: J. M. K. Gray and J. M. Steele, "Studies on Babylonian goal-year astronomy II", Archive for History of Exact Sciences 63 (2009), 611–633.</li>
<li>The 223-month rule: L. Brack-Bernsen, "Ancient and Modern Utilization of the Lunar Data Recorded on the Babylonian Goal-Year Tablets", SEAC conference, Warsaw 1999, 13–39.</li>
<li>Photos of British Museum tablets: © The Trustees of the British Museum, CC BY-NC-SA 4.0, from the Electronic Babylonian Library. Photo of CBS 717: Penn Museum, from the Cuneiform Digital Library Initiative.</li>
<li>Page design after A. Vidyarthi, "BM 32270 and the Babylonian diary of 367 BC" (2026).</li>
</ul>
</main>"""
    scripts = f"<script>const DATA = {data};\nconst IMG = {json.dumps(_images())};</script>\n<script>{Path('page.js').read_text()}</script>\n</body></html>"
    Path("index.html").write_text(_with_bc(html) + scripts)


if __name__ == "__main__":
    main()
