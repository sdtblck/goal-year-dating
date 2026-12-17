# Goal-year dating

This repository finds the goal year of undated fragments of Babylonian Goal-Year Texts.

A Goal-Year Text is a clay tablet that collects old observations of the Moon and the planets to predict one coming year, the goal year. The standard edition (Hunger and Sachs, ADART VI, 2006) has 180 such texts. For 84 of them the goal year is lost.

**Status: draft.** An AI system (Claude) did the analysis, with direction from a person. Nobody examined the tablets. No specialist has reviewed the results.

## Results

Years are in the Seleucid Era (SE). SE 1 began in spring 311 BC, and each SE year covers parts of two of our years. The report with the evidence is `report/index.html`.

Five fragments with a year from their lunar intervals (the "Lunar Six"). "Strength" is our judgement after the tests in the report:

| Fragment | Goal year | Margin | Strength |
|---|---|---|---|
| BM 35223 (No. 140) | SE 158 (154/153 BC) | 11.3 | dated |
| BM 45609 (No. 163) | SE 255 (57/56 BC) | 8.7 | dated |
| BM 34132 (No. 115) | SE 97 (215/214 BC) | 5.7 | probable |
| BM 34631 (No. 130) | SE 146 (166/165 BC) | 5.3 | probable |
| BM 45815 (No. 164) | SE 166 (146/145 BC) | 5.2 | probable |

Six fragments that repeat a passage of a dated tablet:

| Fragment | Goal year |
|---|---|
| BM 34675 (No. 132) | SE 168 (144/143 BC) |
| BM 45877 (No. 166) | SE 118 (194/193 BC) |
| BM 46103 (No. 170) | SE 168 (144/143 BC) |
| BM 34906 (No. 135) | SE 91 (221/220 BC) |
| CBS 717 (No. 176) | SE 158 (154/153 BC) |
| BM 35168 (No. 139) | SE 129 (183/182 BC), probable |

## Layout

| Path | Contents |
|---|---|
| `scripts/lunar_six.py` | The lunar method: parser for the interval lines, computed intervals, score for each goal year |
| `scripts/lunar_rank.py`, `lunar_show.py` | Score each text for each goal year, and rank the years |
| `scripts/lunar_eval.py`, `lunar_subsample.py`, `lunar_sensitivity.py`, `lunar_residuals.py` | Tests on tablets with a known goal year |
| `scripts/lunar_crossfit.py`, `lunar_uncalibrated.py`, `lunar_redteam.py` | Stricter tests, added after a red-team review: calibration from other tablets, no calibration, and a test with the true year removed |
| `scripts/lunar_rank_direct.py`, `lunar_rank_chains.py` | The same method on the Lunar Six tablets of ADART V |
| `scripts/duplicates.py`, `show_duplicates.py`, `compare_pair.py` | Search for fragments that repeat a passage of another text |
| `scripts/date_goal_year.py` | Test of planet observations against computed positions |
| `scripts/planet_visibility.py` | Morning and evening visibility of a planet for each day of a Babylonian year |
| `scripts/fetch_goal_year.py` | Download of the texts from ORACC |
| `scripts/lunar_evidence.py`, `lunar_figures.py` | Data for the tables and the interactive figures of the report |
| `report/build_report.py`, `page.js`, `page.css` | Text, figures and style of the report; the build writes one file, `report/index.html` |
| `data/` | The texts (from ORACC, CC0) and the result files |
| `images/small/` | Small copies of the tablet photos in the report |

## Setup

Run these commands on any Linux or macOS machine with `git` and `uv`.

```bash
git clone git@github.com:sdtblck/goal-year-dating.git
cd goal-year-dating
git clone https://github.com/tingyuansen/Babylonian_Dating.git
git -C Babylonian_Dating checkout 8e06f1d
uv sync
```

The scripts take the positions of the Sun, Moon and planets, and the Babylonian calendar, from the `Babylonian_Dating` clone (Pinheiro and others, arXiv:2610.34297).

## Use

Run the scripts from the top folder of the repository.

```bash
uv run pytest scripts                                  # tests
uv run python scripts/lunar_rank.py data/goal_year_texts.jsonl data/lunar_rank.jsonl   # score all texts (slow)
uv run python scripts/lunar_show.py data/lunar_rank.jsonl   # ranked goal years of each text
uv run python scripts/lunar_detail.py X600165 255      # each interval of one text for one goal year
uv run python scripts/lunar_evidence.py                # data for the tables of the report
uv run python scripts/lunar_figures.py                 # data for the figures of the report (about 5 minutes)
(cd report && uv run python build_report.py)           # writes report/index.html
```

The first run computes the six intervals for each day from 626 BCE to 75 CE and saves them in `data/lunar_tables.npz`.

## Publish the report

The workflow `.github/workflows/pages.yml` publishes `report/index.html` and `report/transcript.html` (the redacted transcript of the session) to GitHub Pages. It does nothing while the repository is private. To publish, run these commands on a machine where `gh` is logged in as the owner:

```bash
gh repo edit sdtblck/goal-year-dating --visibility public --accept-visibility-change-consequences
gh api -X POST repos/sdtblck/goal-year-dating/pages -f build_type=workflow
gh workflow run pages.yml --repo sdtblck/goal-year-dating
```

The page is then at https://sdtblck.github.io/goal-year-dating/. After that, each push that changes `report/index.html` publishes the page again.

## Sources and licences

- Texts: Astronomical Diaries Digital on ORACC (CC0), after H. Hunger and A. Sachs, *Astronomical Diaries and Related Texts from Babylonia*, vols. V and VI.
- Photos of British Museum tablets: © The Trustees of the British Museum, CC BY-NC-SA 4.0, from the Electronic Babylonian Library. Photo of CBS 717: Penn Museum, from the Cuneiform Digital Library Initiative.
- Earlier method: P. J. Huber and J. M. Steele, "Babylonian Lunar Six Tablets", SCIAMVS 8 (2007), 3–36.
