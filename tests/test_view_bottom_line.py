"""Issue #17: The bottom line, the first screen after the cover (AC-24, AC-26).

Each test opens the real page (views/bottom_line.py) and reads what it shows,
in the order design.md draws it:

    four number tiles   A share of shots, B top-five win share, C lopsided games,
                        D playoff win share of the team with more threes
    four rows A to D    a heading, then one takeaway sentence with the row's figures

How the tests find the rows (so the build draws them this way): each row's
heading is its own `st.markdown` that starts with the row letter in bold
("**A  How far has shot selection shifted?**"); the takeaway is the very next
`st.markdown` on the page. The "Back if / Leave if" rules and the
recommendation panel belong to the later Issue (AC-29, AC-30); put them in
captions or after the four rows, never between a heading and its takeaway.

Every figure on screen is checked against an independent SQL answer (each game
as two team rows, the same road tests/test_metrics_playoffs.py and
tests/test_metrics_groups.py take) and against the value the spec names. A
season is named by the year it started (2022 is 2022-23).
"""

import os
import re
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from dashboard.metrics import read_sql
from test_metrics_groups import INDEPENDENT_TEAM_SEASONS, independent_groups
from test_metrics_playoffs import DEFAULT_RANGE, RANGE_BY_TYPE, TEAM_ROWS

ROOT = Path(__file__).resolve().parent.parent
LETTERS = ["A", "B", "C", "D"]
TILE_A, TILE_B, TILE_C, TILE_D = 0, 1, 2, 3

# Shot share and lopsided share, all games in scope, for the two seasons the bottom line names.
LEAGUE_SEASONS = TEAM_ROWS + """
SELECT season,
       1.0 * SUM(fg3a) / SUM(fga) AS share_of_shots,
       1.0 * SUM(CASE WHEN wl = 'W' AND plus_minus >= 20 THEN 1 ELSE 0 END) / (COUNT(*) / 2) AS lopsided
FROM in_scope
WHERE season IN (1985, 2022)
GROUP BY season
"""

CAUSE_WORDS = re.compile(r"\b(cause|causes|because of|prove|proves)\b", re.IGNORECASE)


# ---- reading the page ------------------------------------------------------

@pytest.fixture(scope="module")
def page(engine):
    """The bottom line page, run once, from the project folder."""
    here = os.getcwd()
    os.chdir(ROOT)
    try:
        app = AppTest.from_file(str(ROOT / "views" / "bottom_line.py"), default_timeout=60).run()
    finally:
        os.chdir(here)
    assert not app.exception, app.exception
    return app


@pytest.fixture(scope="module")
def league(engine):
    return read_sql(engine, LEAGUE_SEASONS).set_index("season")


@pytest.fixture(scope="module")
def playoffs_range(engine):
    first, last = DEFAULT_RANGE
    return read_sql(engine, RANGE_BY_TYPE, {"first": first, "last": last}).set_index("season_type")


@pytest.fixture(scope="module")
def accuracy_groups(engine):
    """2022-23 win share of the top five and bottom five teams by accuracy, independently."""
    team_seasons = read_sql(engine, INDEPENDENT_TEAM_SEASONS)
    shares = {}
    for group in ("top", "bottom"):
        won, played = independent_groups(team_seasons, "accuracy", group, "won", "played")[2022]
        shares[group] = won / played
    return shares


def tiles_on(page):
    assert len(page.metric) == 4, f"the bottom line shows {len(page.metric)} tiles, design.md draws 4 (Issue #17)"
    return page.metric


def takeaways_on(page):
    """The four takeaway sentences, A to D: the markdown right after each row heading."""
    markdown = [e.value for e in page.markdown]
    found = []
    for letter in LETTERS:
        heads = [i for i, text in enumerate(markdown) if text.lstrip().startswith(f"**{letter}")]
        assert len(heads) == 1, f"expected one row headed '**{letter}...' on the bottom line, found {len(heads)} (Issue #17)"
        assert heads[0] + 1 < len(markdown), f"row {letter} has no takeaway after its heading"
        found.append(markdown[heads[0] + 1])
    return found


def pct(value):
    """A share as the screen writes it: 0.388 -> '38.8%'."""
    return f"{value * 100:.1f}%"


# ---- AC-24: the figures ----------------------------------------------------

def test_ac24_bottom_line_figures(page, league, playoffs_range, accuracy_groups):
    shots_1985, shots_2022 = float(league.loc[1985, "share_of_shots"]), float(league.loc[2022, "share_of_shots"])
    big_1985, big_2022 = float(league.loc[1985, "lopsided"]), float(league.loc[2022, "lopsided"])
    top, bottom = accuracy_groups["top"], accuracy_groups["bottom"]
    play, reg = playoffs_range.loc["Playoffs"], playoffs_range.loc["Regular Season"]

    # The independent answers are the values the spec names.
    assert (pct(shots_1985), pct(shots_2022)) == ("3.8%", "38.8%")                        # A
    assert (pct(top), pct(bottom)) == ("58.5%", "38.0%")                                   # B
    assert (pct(big_1985), pct(big_2022)) == ("12.8%", "15.6%")                            # C
    assert (pct(play["more_threes"]), pct(reg["more_threes"])) == ("67.4%", "65.7%")       # D, wins
    assert (pct(play["share_of_shots"]), pct(reg["share_of_shots"])) == ("36.1%", "33.9%") # D, shots

    # The four tiles: the figure, with its comparison under it.
    tiles = tiles_on(page)
    expected_tiles = [
        (pct(shots_2022), pct(shots_1985)),
        (pct(top), pct(bottom)),
        (pct(big_2022), pct(big_1985)),
        (pct(play["more_threes"]), pct(reg["more_threes"])),
    ]
    for tile, (value, versus) in zip(tiles, expected_tiles):
        assert tile.value == value, (tile.label, tile.value, value)
        assert f"vs {versus}" in tile.delta, (tile.label, tile.delta, versus)

    # One takeaway per question, each carrying that question's figures.
    figures = [
        [pct(shots_2022), pct(shots_1985)],
        [pct(top), pct(bottom)],
        [pct(big_2022), pct(big_1985)],
        [pct(play["more_threes"]), pct(reg["more_threes"]), pct(play["share_of_shots"]), pct(reg["share_of_shots"])],
    ]
    for letter, takeaway, wanted in zip(LETTERS, takeaways_on(page), figures):
        for figure in wanted:
            assert figure in takeaway, f"row {letter} should show {figure}: {takeaway!r}"

    # The page's title is the bottom line.
    assert len(page.title) == 1 and page.title[0].value == "The bottom line"
    # Row D names its season range, 2013-14 to 2022-23.
    assert "2013" in takeaways_on(page)[3] and "2022" in takeaways_on(page)[3]


# ---- AC-26: plain, one-sentence takeaways ----------------------------------

def test_ac26_takeaways_one_sentence_no_cause_words(page):
    takeaways = takeaways_on(page)
    assert len(takeaways) == 4
    for letter, text in zip(LETTERS, takeaways):
        text = text.strip()
        # One sentence: a decimal point (38.8%) is not a sentence break; a full stop followed
        # by a capital letter is.
        sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text)
        assert len(sentences) == 1, f"row {letter} is {len(sentences)} sentences: {text!r}"
        assert text.endswith((".", "!", "?")), f"row {letter} does not end like a sentence: {text!r}"
        found = CAUSE_WORDS.search(text)
        assert not found, f"row {letter} uses the word {found.group(0)!r}: {text!r}"


# ---- the other figures in the takeaways (added with approval, review of PR #48) ----

EXTRA_SQL = TEAM_ROWS + """
SELECT 'share_2017' AS name, 1.0 * SUM(fg3a) / SUM(fga) AS value FROM in_scope WHERE season = 2017
UNION ALL
SELECT CASE WHEN ABS(fg3m - opp_fg3m) <= 2 THEN 'band_low' ELSE 'band_high' END,
       1.0 * SUM(CASE WHEN wl = 'W' AND plus_minus >= 20 THEN 1 ELSE 0 END) / (COUNT(*) / 2)
FROM in_scope
WHERE ABS(fg3m - opp_fg3m) <= 2 OR ABS(fg3m - opp_fg3m) >= 6
GROUP BY 1
"""


def test_ac24_other_takeaway_figures_reconcile(page, engine):
    """33.8% (2017-18), 48.3% (the rest), 25.1% and 11.8% (gap bands) equal independent answers."""
    extra = read_sql(engine, EXTRA_SQL).set_index("name")["value"].astype(float)
    team_seasons = read_sql(engine, INDEPENDENT_TEAM_SEASONS)
    won, played = independent_groups(team_seasons, "accuracy", "rest", "won", "played")[2022]
    expected = {"A": pct(extra["share_2017"]), "B": pct(won / played),
                "C": pct(extra["band_high"]), "C ": pct(extra["band_low"])}
    assert list(expected.values()) == ["33.8%", "48.3%", "25.1%", "11.8%"]
    takeaways = dict(zip(LETTERS, takeaways_on(page)))
    for row_letter, figure in expected.items():
        assert figure in takeaways[row_letter.strip()], (row_letter, figure, takeaways[row_letter.strip()])


# ---- Issue #31: the recommendation panel (AC-29, AC-30) --------------------
#
# How the tests find the panel (so the build draws it this way): the panel
# starts at one `st.subheader` whose text starts with "Recommendation", and
# everything after it on the page belongs to the panel, because design.md
# draws the panel as the last thing on the screen. Inside it:
#
#   - each of the four rows carries the plain-text label "Points toward moving
#     the line back" or "Points toward leaving it";
#   - the lean sentence and the rows are `st.markdown`; none of them may start
#     with "**A", "**B", "**C" or "**D", which mark the four rows above;
#   - the shorter-line background figures and the fixed-figures note are
#     `st.caption`, so they read as background and stay out of the four rows.

MOVING, LEAVING = "points toward moving the line back", "points toward leaving it"
INPUTS = ["selectbox", "select_slider", "slider", "multiselect", "radio", "number_input",
          "text_input", "text_area", "date_input", "checkbox", "toggle", "button"]

GAMES_2017 = TEAM_ROWS + "SELECT COUNT(*) / 2 FROM in_scope WHERE season = 2017"

SHORTER_LINE = TEAM_ROWS + """
SELECT CASE WHEN season <= 1993 THEN 'before' WHEN season <= 1996 THEN 'during' ELSE 'after' END AS period,
       1.0 * SUM(fg3a) / SUM(fga) AS value
FROM in_scope
WHERE season BETWEEN 1991 AND 1999
GROUP BY 1
"""


def in_order(block):
    """Every element on the page, in the order the reader meets it."""
    for child in block.children.values():
        if hasattr(child, "children"):
            yield from in_order(child)
        else:
            yield child


def panel_on(app):
    """The elements of the recommendation panel: everything after its subheader."""
    elements = list(in_order(app.main))
    starts = [i for i, e in enumerate(elements)
              if e.type == "subheader" and str(e.value).startswith("Recommendation")]
    assert len(starts) == 1, (
        f"expected one subheader starting 'Recommendation' on the bottom line, found {len(starts)} (Issue #31)")
    return elements[starts[0] + 1:]


def words(elements, kind=None):
    """The text of these elements, of one kind ('markdown', 'caption') or of all."""
    return " ".join(str(getattr(e, "value", "")) for e in elements if kind is None or e.type == kind)


def run_bottom_line(session=None):
    here = os.getcwd()
    os.chdir(ROOT)
    try:
        app = AppTest.from_file(str(ROOT / "views" / "bottom_line.py"), default_timeout=60)
        for key, value in (session or {}).items():
            app.session_state[key] = value
        app.run()
    finally:
        os.chdir(here)
    assert not app.exception, app.exception
    return app


def test_ac29_panel_shows_comparisons_and_lean(page, engine, league, playoffs_range, accuracy_groups):
    """The panel shows each comparison's figures, which way each points, and one lean sentence."""
    rows = words(panel_on(page), "markdown")
    extra = read_sql(engine, EXTRA_SQL).set_index("name")["value"].astype(float)
    team_seasons = read_sql(engine, INDEPENDENT_TEAM_SEASONS)
    won, played = independent_groups(team_seasons, "accuracy", "rest", "won", "played")[2022]
    games_2017 = int(read_sql(engine, GAMES_2017).iloc[0, 0])
    play, reg = playoffs_range.loc["Playoffs"], playoffs_range.loc["Regular Season"]

    figures = {
        "A": [pct(float(league.loc[2022, "share_of_shots"])), pct(extra["share_2017"]), f"{games_2017:,}"],
        "B": [pct(accuracy_groups["top"]), pct(won / played), pct(accuracy_groups["bottom"])],
        "C": [pct(float(league.loc[2022, "lopsided"])), pct(float(league.loc[1985, "lopsided"])),
              pct(extra["band_high"]), pct(extra["band_low"])],
        "D": [pct(play["share_of_shots"]), pct(reg["share_of_shots"]),
              pct(play["more_threes"]), pct(reg["more_threes"])],
    }
    # The independent answers are the values AC-29 names.
    assert figures == {
        "A": ["38.8%", "33.8%", "1,312"],
        "B": ["58.5%", "48.3%", "38.0%"],
        "C": ["15.6%", "12.8%", "25.1%", "11.8%"],
        "D": ["36.1%", "33.9%", "67.4%", "65.7%"],
    }
    for letter, wanted in figures.items():
        for figure in wanted:
            assert figure in rows, f"the panel's row {letter} should show {figure}"

    # All four comparisons point toward moving, and one sentence states the lean.
    lower = rows.lower()
    assert lower.count(MOVING) == 4 and lower.count(LEAVING) == 0, lower
    assert lower.count("the evidence leans toward moving the line back") == 1, lower


def test_ac29_shorter_line_background_figures(page, engine):
    """10.3%, 20.2% and 16.5% are shown as background, outside the count of four."""
    periods = read_sql(engine, SHORTER_LINE).set_index("period")["value"].astype(float)
    shown = [pct(periods[p]) for p in ("before", "during", "after")]
    assert shown == ["10.3%", "20.2%", "16.5%"]

    panel = panel_on(page)
    background, rows = words(panel, "caption"), words(panel, "markdown")
    for figure in shown:
        assert figure in background, f"the panel's background caption should show {figure}"
        assert figure not in rows, f"{figure} is background: it does not belong in the four rows or the lean"
    labels = rows.lower().count(MOVING) + rows.lower().count(LEAVING)
    assert labels == 4, f"the lean counts four comparisons, the panel labels {labels}"


def test_ac30_panel_fixed_when_filters_change(page):
    """Nothing in the panel changes with the season filter or the season range."""
    before = words(panel_on(page))
    # No filter reaches the page: it offers no input of any kind.
    for kind in INPUTS:
        assert len(getattr(page, kind)) == 0, f"the bottom line has a {kind}; its figures are fixed"
    # A reader who has set the filters on sections 2 and 4 sees the same panel.
    after = run_bottom_line({"season": 2015, "first_season": 1993, "last_season": 1993})
    assert words(panel_on(after)) == before


def test_ac30_panel_wording_no_cause_words_names_aubrey(page):
    """The panel uses no cause or proof wording and says the decision is Aubrey's."""
    text = words(panel_on(page))
    found = CAUSE_WORDS.search(text)
    assert not found, f"the panel uses the word {found.group(0)!r}"
    assert re.search(r"decision is Aubrey['’]s", text), "the panel should say the decision is Aubrey's"


# ---- the lean sentence for every outcome (added with approval, review of PR #49) ----

def made_up_comparisons(moving):
    """Comparison parts where only the questions in `moving` point toward moving the line back."""
    rows = []
    for question, parts in (("A", 1), ("B", 2), ("C", 2), ("D", 2)):
        for number in range(1, parts + 1):
            lower = (question, number) == ("B", 2)
            holds = question in moving
            value, against = (0.40, 0.50) if lower == holds else (0.60, 0.50)
            rows.append((question, number, value, against, "lower" if lower else "higher",
                         1000.0 if question == "A" else float("nan")))
    return pd.DataFrame(rows, columns=["question", "part", "value", "against", "rule", "games"])


@pytest.mark.parametrize("moving, lean, count", [
    ("ABCD", "the evidence leans toward moving the line back", "all four comparisons point toward moving it"),
    ("ABC", "the evidence leans toward moving the line back", "three of the four comparisons point toward moving it"),
    ("AB", "the evidence shows no clear lean", "two of the four comparisons point each way"),
    ("A", "the evidence leans toward leaving it", "three of the four comparisons point toward leaving it"),
    ("", "the evidence leans toward leaving it", "all four comparisons point toward leaving it"),
])
def test_ac29_lean_sentence_for_each_outcome(engine, monkeypatch, moving, lean, count):
    """Whatever the four comparisons say, the panel labels each row and states the lean the spec's way."""
    import streamlit as st
    from dashboard import metrics

    monkeypatch.setattr(metrics, "evidence_comparisons", lambda engine: made_up_comparisons(moving))
    st.cache_data.clear()   # the page keeps the real figures for ten minutes
    try:
        rows = words(panel_on(run_bottom_line()), "markdown").lower()
    finally:
        st.cache_data.clear()
    assert (rows.count(MOVING), rows.count(LEAVING)) == (len(moving), 4 - len(moving)), rows
    assert lean in rows and count in rows, rows
    assert "decision is aubrey" in rows


# ---- Issue #23: the bottom line ignores the filters (AC-25) ----------------

def shown(app):
    """Every figure and sentence on the page: headline, tiles, rows and panel."""
    tiles = [(m.label, m.value, m.delta) for m in app.metric]
    text = [str(getattr(e, "value", "")) for e in in_order(app.main) if e.type != "metric"]
    return tiles, text


def test_ac25_bottom_line_fixed(page):
    """Change the season filter and the season range: no figure on the bottom line changes."""
    from test_view_wins import open_and_pick

    # The reader really changes the season filter on section 2 ...
    wins = open_and_pick(2015)
    picked = wins.session_state["season"]
    # ... and arrives on the bottom line with that season and another range set.
    after = run_bottom_line({"season": picked, "first_season": 1985, "last_season": 1994})
    assert shown(after) == shown(page)
    for kind in INPUTS:
        assert len(getattr(after, kind)) == 0, f"the bottom line has a {kind}; its figures are fixed"
