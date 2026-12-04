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
