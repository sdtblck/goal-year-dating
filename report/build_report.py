"""Build the illustrated report as one HTML file. Run from the report folder."""

import base64
import json
from html import escape
from pathlib import Path

import figures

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
        "Margin 5.3. All three remarks on month length agree. The planet lines of the same fragment agree too: see below.",
    ),
    (
        "X600166",
        "BM 45815 (No. 164): goal year SE 166",
        "ebl_BM.45815.jpg",
        "Margin 5.1. The one bad value (month XI, day 16) is on a line that the editor marks as a scribal error. One day earlier it fits.",
    ),
]

_LUNAR_SUMMARY = [
    ("BM 35223 (No. 140)", "SE 158", "8 of 8", "11.3", "2 of 2 month lengths"),
    ("BM 45609 (No. 163)", "SE 255", "29 of 35", "8.7", "5 of 6 month lengths"),
    ("BM 34132 (No. 115)", "SE 97", "8 of 8", "5.7", "1 of 1 month length"),
    (
        "BM 34631 (No. 130)",
        "SE 146",
        "9 of 9",
        "5.3",
        "3 of 3 month lengths; Saturn and Mars lines",
    ),
    ("BM 45815 (No. 164)", "SE 166", "9 of 10", "5.1", "2 of 3 month lengths"),
]

_HUBER = [
    ("BM 35390", "246 to 244 BCE", "The same three years"),
    ("BM 55554", "591 to 580 BCE", "The same: columns at 591, 590, 581 and 580 BCE"),
    ("BM 34583 + 35698", "371 BCE?", "The same, in first place"),
    ("BM 35044", "309 BCE?", "The same, in first place"),
    ("BM 50753", "552 BCE?", "Second place, 0.3 behind the first"),
    ("BM 55558", "444 BCE?", "Fourth place"),
    ("BM 34810", "291 BCE?", "Not in the first five"),
]

_CSS = """
body { font: 17px/1.6 Georgia, 'Times New Roman', serif; color: #1a1a1a; background: #fff; max-width: 760px; margin: 32px auto; padding: 0 16px; }
h1 { font-size: 30px; line-height: 1.2; margin: 0 0 6px; }
h2 { font-size: 22px; margin: 36px 0 8px; }
h3 { font-size: 17px; margin: 22px 0 6px; }
p, li { margin: 0 0 10px; }
ul, ol { padding-left: 22px; margin: 0 0 10px; }
.dek { font-size: 19px; color: #444; margin: 0 0 6px; }
.meta, .notice { color: #555; font-size: 14px; }
.notice { border-left: 3px solid #bbb; padding-left: 10px; margin: 12px 0 20px; }
table { border-collapse: collapse; width: 100%; font: 13px/1.4 -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; margin: 8px 0 12px; }
th, td { border-bottom: 1px solid #ddd; padding: 5px 8px; text-align: left; vertical-align: top; }
th { border-bottom: 2px solid #999; }
figure { margin: 18px 0; }
figure img { max-width: 100%; max-height: 420px; background: #000; display: block; margin: 0 auto; }
figcaption { font: 13px/1.45 -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; color: #444; margin-top: 6px; }
figcaption b { color: #1a1a1a; }
.photos { display: flex; gap: 10px; align-items: flex-start; }
.photos figure { flex: 1; margin: 8px 0; }
details { border-top: 1px solid #ddd; padding: 8px 0; }
details:last-of-type { border-bottom: 1px solid #ddd; }
summary { cursor: pointer; font-weight: bold; }
.note { font-size: 15px; }
@media (max-width: 600px) { .photos { flex-direction: column; } body { font-size: 16px; } }
"""


def _img(name: str) -> str:
    data = base64.b64encode((_IMG / name).read_bytes()).decode()
    return f"data:image/jpeg;base64,{data}"


def _figure(svg: str, number: int, title: str, text: str) -> str:
    return f"<figure>{svg}<figcaption><b>Figure {number}. {escape(title)}</b> {escape(text)}</figcaption></figure>"


def _table(head: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    cells = "".join(f"<th>{escape(h)}</th>" for h in head)
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(c)}</td>" for c in row) + "</tr>" for row in rows
    )
    return f"<table><tr>{cells}</tr>{body}</table>"


def _fragment(f: dict) -> str:
    photos = "".join(
        f'<figure><img src="{_img(name)}" alt="{escape(caption)}"><figcaption>{escape(caption)}</figcaption></figure>'
        for name, caption in f["photos"]
    )
    return (
        f'<details><summary>{escape(f["title"])}</summary><div class="photos">{photos}</div>'
        + _table(("Fragment", f["other"]), f["rows"])
        + f'<p class="note">{escape(f["note"])}</p></details>'
    )


def _degrees(low: float, high: float) -> str:
    def one(v: float) -> str:
        whole, minutes = int(v), round((v - int(v)) * 60)
        return f"{whole}° {minutes}'" if minutes else f"{whole}°"

    return one(low) if high == low else f"{one(low)} or a little more"


def _lunar(evidence: dict) -> str:
    parts = []
    for tablet, title, photo, note in _LUNAR:
        rows = [
            (
                f"{r['month']}, day {r['day']}",
                r["kind"],
                _degrees(r["low"], r["high"]),
                f"{r['computed']:.1f}°",
                f"{r['low'] - r['computed']:+.1f}°",
            )
            for r in evidence[tablet]["rows"]
        ]
        source = evidence[tablet]["rows"][0]["source"].rsplit(" ", 1)[0]
        parts.append(
            f'<details><summary>{escape(title)}</summary><figure><img src="{_img(photo)}" alt="{escape(title)}">'
            f"<figcaption>{escape(title.split(':')[0])}. Photo: © The Trustees of the British Museum.</figcaption></figure>"
            f'<p class="note">{escape(note)} The scribes observed these intervals in {escape(source)}.</p>'
            + _table(
                (
                    "Month and day in the text",
                    "Interval",
                    "Tablet",
                    "Computed",
                    "Difference",
                ),
                rows,
            )
            + "</details>"
        )
    return "".join(parts)


def main() -> None:
    evidence = json.loads(Path("../data/lunar_evidence.json").read_text())
    fig = json.loads(Path("../data/lunar_figures.json").read_text())
    order = [tablet for tablet, *_ in _LUNAR]
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dating Babylonian sky records from the Moon</title><style>{_CSS}</style></head><body>
<h1>Dating Babylonian sky records from the Moon</h1>
<p class="dek">Eleven undated fragments of Babylonian Goal-Year Texts get a year. Five get it from their Moon measurements.</p>
<p class="meta">17 December 2026 · draft</p>
<p class="notice">An AI system (Claude) did this analysis and wrote this report, with direction from a person. Nobody examined the tablets. No specialist has reviewed the results. Corrections are welcome.</p>

<h2>Summary</h2>
<p>We found the year of eleven Babylonian tablet fragments that the catalogues list as undated.</p>
<ul>
<li><b>Five fragments from the Moon.</b> Each fragment records time intervals between the Moon and the Sun on the horizon. We computed these intervals for each day of seven centuries. For each fragment, one year fits much better than every other year.</li>
<li><b>Six fragments from copies.</b> Each fragment repeats a passage of a tablet that has a year.</li>
</ul>
<p>The lunar method is not new. Huber and Steele published a method of this kind in 2007 for other tablets. Steele wrote then that he hoped someone would apply it to the undated Goal-Year Texts. We found no publication that did so.</p>
<figure><img src="{_img("ebl_BM.45609.jpg")}" alt="The fragment BM 45609, all sides">
<figcaption><b>The fragment BM 45609.</b> The catalogues give it no year. Its 35 readable Moon intervals fit the year 57 BCE. Photo: © The Trustees of the British Museum.</figcaption></figure>

<h2>Background</h2>
<p>Scholars in Babylon recorded the sky night by night for about 700 years. They wrote on clay tablets in cuneiform script. Most of the tablets are now in the British Museum (museum numbers that start with BM), and most are broken.</p>
<p>The scholars knew that the sky repeats. Venus returns to almost the same place on the same date after 8 years. Jupiter does so after 71 or 83 years, Mercury after 46, Saturn after 59, Mars after 47 or 79, and the Moon after 18.</p>
<p>They used this to predict. To prepare for a coming year, a scribe copied the old observations that would repeat in that year onto one tablet. The coming year is the <b>goal year</b>, and the tablet is a <b>Goal-Year Text</b>. A text for goal year G has Venus observations from 8 years before G, Moon observations from 18 years before G, and so on.</p>
<p>The standard edition (Hunger and Sachs, 2006) has 180 Goal-Year Texts. For 84 of them the goal year is lost, because the part of the tablet that named the years is broken off. To date a fragment means to find its goal year. The goal year gives the year of each observation on the fragment. A scribe probably wrote the tablet shortly before its goal year, but a later copy is possible.</p>
<p>Years in this report are in the Seleucid Era (SE), the count that the scribes used. SE 1 began in 311 BCE.</p>

<h2>What the scribes measured</h2>
<p>Six times each month, the scribes measured how long the Moon and the Sun were apart on the horizon. One line reads: "The 14th, moonset to sunrise: 6° 40'". The unit is the time degree: 1° is 4 minutes. Scholars call these intervals the Lunar Six.</p>
{_figure(figures.lunar_six(), 1, "The Lunar Six.", "The scribes measured one interval at the new crescent, four around full moon, and one at the last crescent.")}
<p>These intervals change from month to month in a pattern that does not repeat exactly. So a list of intervals works like a fingerprint of its year. Most undated fragments hold such lines.</p>

<h2>The method</h2>
<ol>
<li><b>Compute.</b> A program computes the six intervals at Babylon for each day from 626 BCE to 75 CE.</li>
<li><b>Compare.</b> For each candidate goal year, the program compares the intervals on the fragment with the computed intervals. The Moon data for a goal-year month come from 223 months earlier, which is about 18 years.</li>
<li><b>Score.</b> Each year gets a score. A close fit gives a high score. The program allows for scribal errors: a few bad values do not ruin a year.</li>
</ol>
{_figure(figures.fit_example(fig["example"], "BM 45609"), 2, "What a fit looks like.", "Each dot is one interval of BM 45609. A dot on the diagonal means that the tablet and the computation agree. The grey band is 1.5° wide on each side. In the best year, 20 of 35 dots are in the band. The second-best year is also close, and the score separates them. A wrong year looks like the third panel.")}
<p>The <b>margin</b> is the score of the best year minus the score of the second-best year. A large margin means that one year is alone at the top. We searched the goal years SE 50 to 260. The dated Goal-Year Texts have goal years SE 75 to 256.</p>
{_figure(figures.score_curves(fig["curves"], order), 3, "One year is ahead of the others.", "Each row is one fragment, and each bar is one candidate goal year. A higher bar is a better fit. The figure cuts off bars that are more than 30 below the best year. BM 45609 has a thirteenth month, so few years are possible for it.")}

<h2>Does the method work?</h2>
<p>We tested it on the tablets that have a known goal year.</p>
<ul>
<li><b>Accuracy of the computation.</b> The computed intervals agree with the Babylonian values to about 1.0° to 1.5°. About 5 to 8 of each 100 values are outliers.</li>
<li><b>Whole tablets.</b> Each dated tablet with a margin of 5 or more gets its known goal year: 23 of 23.</li>
<li><b>Small pieces.</b> We cut two-month pieces from the dated tablets, to imitate fragments. With a margin of 5 or more, 17 of 17 pieces get the right year. With a margin of 3.5 to 5, 3 of 12 get a wrong year.</li>
</ul>
<p>So we claim a year only when the margin is 5 or more.</p>
{_figure(figures.validation(fig["validation"]), 4, "The margin shows when to trust a result.", "Each bar counts tablets with a known goal year. Blue is the number that the method dated correctly. With a margin of 5 or more, all 40 cases are correct.")}
<p><b>Agreement with published work.</b> Two published results gave us further tests.</p>
<ul>
<li>Gray and Steele (2009) found that early Goal-Year Texts list the Moon data under the month names of the goal year, and that later texts use the month names of the year of observation. Our program tries both conventions. Its choice agrees with their paper for all eleven tablets that we tested.</li>
<li>Huber and Steele (2007) dated seven Lunar Six tablets of other kinds. Our program gives the same first choice for four of them. The other three are among the dates that they marked as uncertain.</li>
</ul>
{_table(("Tablet", "Huber and Steele (2007)", "This method"), _HUBER)}

<h2>Results: five fragments dated from the Moon</h2>
<p>"No." is the number of the text in the edition. "Intervals that fit" counts values within 3° of the computed value. The scribes also noted whether a month had 29 or 30 days. The score does not use these notes, so they are an independent check.</p>
{_table(("Fragment", "Goal year", "Intervals that fit", "Margin", "Independent checks"), _LUNAR_SUMMARY)}
<p>The results stay in first place when we change the error model (wider or narrower errors, more or fewer outliers). One exception: without the calibration of the computed values, BM 34631 drops to second place.</p>
<p>The method also confirms the editor's uncertain "SE 150?" for BM 35587 (margin 13.9).</p>
<h3>Evidence for each fragment</h3>
<p>Open a fragment to see its photo and each interval next to the computed value.</p>
{_lunar(evidence)}
<h3>The planet lines of BM 34631</h3>
<p>BM 34631 also has Saturn and Mars lines. A Goal-Year Text for SE 146 takes Saturn from SE 87, and Mars from SE 67 and SE 99.</p>
<ul>
<li><b>Saturn, SE 87: agrees.</b> The text has Saturn's first appearance in Scorpius on month VIII day 10, and a station above the star α Scorpii near month XII day 8. The computed Saturn is in Scorpius on the first date, and close to α Scorpii on the second.</li>
<li><b>Mars, SE 67: agrees.</b> The text has a station behind the star γ Virginis, and Mars' rising at sunset near month XI day 18. The computed Mars stops east of γ Virginis in month X, and is opposite the Sun near month XI day 21.</li>
<li><b>Mars, SE 99: one conflict.</b> The text has Mars below the star α Geminorum on month III day 16. The computed Mars is there one month later. We have no explanation.</li>
</ul>

<h2>Six more fragments, dated from copies</h2>
<p>Scribes made several copies of each Goal-Year Text. A program compared the observations in all 180 texts and searched for chains of identical observations. We then read each candidate line by line. Six fragments passed, and twelve candidates failed.</p>
{_table(("Fragment", "Repeats a passage of", "Goal year", "Passage", "Agreement"), _SUMMARY_ROWS)}
<p>Open a fragment to see its lines next to the lines of the dated tablet. The text is Hunger's English translation. Square brackets mark broken clay.</p>
{"".join(_fragment(f) for f in _FRAGMENTS)}
<p style="margin-top:12px">Two checks support these matches. Between two dated tablets, all 4 chains of four or more identical Moon lines join tablets with the same goal year. For BM 34675, the five Mars observations fit the computed sky in only 5 of 701 years, and one of them is the expected year, SE 121.</p>
<p>The lunar method confirms one of the six (BM 46103, margin 5.7). It does not confirm BM 34906: four of its intervals fit only if the restored day numbers are one day later.</p>

<h2>Is this new?</h2>
<p>We searched the literature and three catalogues: the online edition (ORACC), the Electronic Babylonian Library (eBL) and the Cuneiform Digital Library Initiative (CDLI). None gives a year for any of the eleven fragments. The eBL describes the British Museum fragments as "not datable".</p>
<p>We read Huber and Steele (2007), Gray and Steele (2008 and 2009), Gray's thesis (2009), Steele's and Horowitz's reviews of the edition, and Brack-Bernsen (2020). We did not read Huber and Britton (2007) or the printed commentary of the edition. Our computation tools come from Pinheiro and others (2026), who dated Astronomical Diaries. That work does not cover Goal-Year Texts.</p>

<h2>Limits</h2>
<ul>
<li>We used the English translations of the online edition, not the tablets.</li>
<li>The search can have missed printed work.</li>
<li>The range SE 50 to 260 is an assumption. Without it, BM 35223 and BM 34132 have close competitors centuries earlier.</li>
<li>The tests give 40 right answers of 40 at a margin of 5 or more. That number is too small to exclude an error rate of a few percent.</li>
<li>Each goal year from a copy depends on the goal year of the dated tablet. Three of the six copies differ from the dated tablet in one or two details.</li>
</ul>

<h2>Code</h2>
<p>The code and the result files are at <a href="{_REPO}">{_REPO.removeprefix("https://")}</a> (private repository).</p>

<h2>Sources</h2>
<ul>
<li>Texts: Astronomical Diaries Digital on ORACC (CC0), after H. Hunger and A. Sachs, <i>Astronomical Diaries and Related Texts from Babylonia</i>, vols. V (2001) and VI (2006).</li>
<li>Positions of the Sun, Moon and planets, and the calendar: L. Carrit Delgado Pinheiro and others, "Automated, auditable dating of the Babylonian Astronomical Diaries with language models and astronomical tools", arXiv:2610.34297 (2026).</li>
<li>Earlier method: P. J. Huber and J. M. Steele, "Babylonian Lunar Six Tablets", SCIAMVS 8 (2007), 3–36.</li>
<li>The proposal: J. M. Steele, review of ADART VI, Aestimatio 4 (2007), 144–147.</li>
<li>Month names: J. M. K. Gray and J. M. Steele, "Studies on Babylonian goal-year astronomy II", Archive for History of Exact Sciences 63 (2009), 611–633.</li>
<li>The 223-month rule: L. Brack-Bernsen, "Ancient and Modern Utilization of the Lunar Data Recorded on the Babylonian Goal-Year Tablets", SEAC conference, Warsaw 1999, 13–39.</li>
<li>Photos of British Museum tablets: © The Trustees of the British Museum, CC BY-NC-SA 4.0, from the Electronic Babylonian Library. Photo of CBS 717: Penn Museum, from the Cuneiform Digital Library Initiative.</li>
</ul>
</body></html>"""
    Path("index.html").write_text(html)


if __name__ == "__main__":
    main()
