"""Issue #22: section 4, "Whether the playoffs differ", at its default range
(AC-14, AC-15, AC-16, AC-28, AC-31).

Each test opens the real page (views/playoffs.py) and reads what it shows: the
headline, the three number tiles and the four charts, in the order design.md
draws them:

    chart 1  three-point share of shots, playoffs vs regular season by season (compare_lines)
    chart 2  three-point accuracy, playoffs vs regular season by season       (compare_lines)
    chart 3  win share of the team that made more threes, by game type        (ranked_bar)
    chart 4  share of games won by 20+ points, by game type                   (ranked_bar)

    tile 1   playoff three-point share of shots, pooled over the range, vs regular season
    tile 2   playoff win share of the team with more threes, vs regular season
    tile 3   playoff share of games won by 20+, vs regular season

Every figure on screen is checked against an independent SQL answer (the same
ones tests/test_metrics_playoffs.py uses: each game as two team rows), and the
values the spec names are checked against the spec. A season is named by the
year it started (2022 is 2022-23).

The season range is fixed at 2013-14 to 2022-23 until the filter task, so the
"1993-94 only" half of AC-28 is checked on the figure the screen calls; the
note that replaces the playoff figure on screen belongs to the filter task
(AC-18).
"""

import json
import math
import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from dashboard.metrics import read_sql, share_of_shots_by_type
from test_metrics_playoffs import BY_SEASON_AND_TYPE, DEFAULT_RANGE, NO_PLAYOFFS, RANGE_BY_TYPE, SEASONS
from test_view_wins import _numbers, pick, points, read_chart

ROOT = Path(__file__).resolve().parent.parent
MISSING_SEASON = 2012  # 2012-13: no regular season in the data
SHARE_CHART, ACCURACY_CHART, MORE_THREES_CHART, LOPSIDED_CHART = 0, 1, 2, 3


# ---- reading the page ------------------------------------------------------

@pytest.fixture(scope="module")
def page(engine):
    """The section 4 page, run once, from the project folder."""
    here = os.getcwd()
    os.chdir(ROOT)
    try:
        app = AppTest.from_file(str(ROOT / "views" / "playoffs.py"), default_timeout=60).run()
    finally:
        os.chdir(here)
    assert not app.exception, app.exception
    return app


@pytest.fixture(scope="module")
def by_season(engine):
    """Independent share of shots and accuracy for every season and game type."""
    return read_sql(engine, BY_SEASON_AND_TYPE).set_index(["season", "season_type"])


@pytest.fixture(scope="module")
def default_range(engine):
    first, last = DEFAULT_RANGE
    return read_sql(engine, RANGE_BY_TYPE, {"first": first, "last": last}).set_index("season_type")


def charts_on(page):
    found = page.get("plotly_chart")
    assert len(found) == 4, f"section 4 shows {len(found)} charts, design.md draws 4 (Issue #22)"
    return found


def tiles_on(page):
    assert len(page.metric) == 3, f"section 4 shows {len(page.metric)} tiles, design.md draws 3 (Issue #22)"
    return page.metric


def season_lines(page, number):
    """A season-by-season chart as ({line name: {season: value or None}}, notes, dotted lines)."""
    element = charts_on(page)[number]
    lines, notes = read_chart(element)
    shapes = json.loads(element.proto.spec)["layout"].get("shapes", [])
    dotted = sorted(int(s["x0"]) for s in shapes if s.get("line", {}).get("dash") == "dot")
    return lines, notes, dotted


def bars(page, number):
    """A bar chart as {bar label: value}."""
    (trace,) = json.loads(charts_on(page)[number].proto.spec)["data"]
    return dict(zip(trace["y"], _numbers(trace["x"])))


def bar(drawn, first_word):
    """The bar whose label starts with 'playoffs' or 'regular'; returns (label, value)."""
    matches = [(label, v) for label, v in drawn.items() if label.lower().startswith(first_word)]
    assert len(matches) == 1, f"expected one '{first_word}...' bar, found {list(drawn)}"
    return matches[0]


def whole_page_text(page):
    """Every piece of words on the page: headline, captions, tiles, chart labels."""
    parts = [e.value for e in page.subheader] + [e.value for e in page.caption]
    parts += [e.value for e in page.markdown] + [e.value for e in page.title]
    for tile in page.metric:
        parts += [tile.label, tile.value, tile.delta or ""]
    for chart in page.get("plotly_chart"):
        spec = json.loads(chart.proto.spec)
        parts += [str(t.get("name") or "") for t in spec["data"]]
        parts += [str(label) for t in spec["data"] for label in t.get("y", []) if isinstance(label, str)]
        parts += [a["text"] for a in spec["layout"].get("annotations", [])]
    return "\n".join(parts)


def drawn(line):
    return {s: v for s, v in line.items() if v is not None}


# ---- AC-14: share of shots and accuracy by season ---------------------------

def test_ac14_section4_by_season_lines(page, by_season):
    for number, measure in ((SHARE_CHART, "share_of_shots"), (ACCURACY_CHART, "accuracy")):
        lines, _, _ = season_lines(page, number)
        playoffs, regular = pick(lines, "playoff"), pick(lines, "regular")
        # 32 seasons show both lines; the five without playoff games show only the regular season.
        assert sorted(drawn(regular)) == SEASONS
        assert sorted(drawn(playoffs)) == [s for s in SEASONS if s not in NO_PLAYOFFS]
        assert len(drawn(playoffs)) == 32
        for season, value in drawn(regular).items():
            expected = by_season.loc[(season, "Regular Season"), measure]
            assert value == pytest.approx(float(expected), rel=1e-9), (measure, "regular", season)
        for season, value in drawn(playoffs).items():
            expected = by_season.loc[(season, "Playoffs"), measure]
            assert value == pytest.approx(float(expected), rel=1e-9), (measure, "playoffs", season)

    # AC-14: 39.3% and 35.1% in the 2022-23 playoffs, 38.7% and 36.1% in the 2022-23 regular season
    share, _, _ = season_lines(page, SHARE_CHART)
    accuracy, _, _ = season_lines(page, ACCURACY_CHART)
    assert (points(pick(share, "playoff")[2022]), points(pick(accuracy, "playoff")[2022])) == (39.3, 35.1)
    assert (points(pick(share, "regular")[2022]), points(pick(accuracy, "regular")[2022])) == (38.7, 36.1)


# ---- AC-15: win share of the team that made more threes ---------------------

def test_ac15_section4_more_threes_bars(page, default_range):
    drawn_bars = bars(page, MORE_THREES_CHART)
    assert len(drawn_bars) == 2
    (_, playoffs), (_, regular) = bar(drawn_bars, "playoff"), bar(drawn_bars, "regular")
    # AC-15: 67.4% of playoff games and 65.7% of regular-season games
    assert (points(playoffs), points(regular)) == (67.4, 65.7)
    assert playoffs == pytest.approx(float(default_range.loc["Playoffs", "more_threes"]), rel=1e-9)
    assert regular == pytest.approx(float(default_range.loc["Regular Season", "more_threes"]), rel=1e-9)

    # The second tile and the headline say the same thing.
    tile = tiles_on(page)[1]
    assert tile.value == "67.4%" and "65.7%" in tile.delta
    assert tile.delta.startswith(f"+{(playoffs - regular) * 100:.1f} pts")
    headline = " ".join(e.value for e in page.subheader)
    assert "67.4%" in headline and "65.7%" in headline


# ---- AC-16: games won by 20 points or more ----------------------------------

def test_ac16_section4_lopsided_bars(page, default_range):
    drawn_bars = bars(page, LOPSIDED_CHART)
    assert len(drawn_bars) == 2
    (playoff_label, playoffs), (regular_label, regular) = bar(drawn_bars, "playoff"), bar(drawn_bars, "regular")
    # AC-16: 20.0% of 838 playoff games and 16.0% of 11,979 regular-season games
    assert (points(playoffs), points(regular)) == (20.0, 16.0)
    assert playoffs == pytest.approx(float(default_range.loc["Playoffs", "lopsided"]), rel=1e-9)
    assert regular == pytest.approx(float(default_range.loc["Regular Season", "lopsided"]), rel=1e-9)
    assert "838" in playoff_label and "11,979" in regular_label
    assert int(default_range.loc["Playoffs", "games"]) == 838
    assert int(default_range.loc["Regular Season", "games"]) == 11979

    tile = tiles_on(page)[2]
    assert tile.value == "20.0%" and "16.0%" in tile.delta
    assert tile.delta.startswith(f"+{(playoffs - regular) * 100:.1f} pts")


# ---- AC-28: share of shots pooled over the range ----------------------------

def test_ac28_section4_pooled_share_tile(page, engine, default_range):
    # AC-28: three-pointers were 36.1% of playoff shots and 33.9% of regular-season shots,
    # pooled over every game in the range (not an average of the ten season shares).
    playoffs = float(default_range.loc["Playoffs", "share_of_shots"])
    regular = float(default_range.loc["Regular Season", "share_of_shots"])
    assert (points(playoffs), points(regular)) == (36.1, 33.9)
    tile = tiles_on(page)[0]
    assert tile.value == "36.1%" and "33.9%" in tile.delta
    assert tile.delta.startswith(f"+{(playoffs - regular) * 100:.1f} pts")
    # The game counts, 838 playoff games and 11,979 regular-season games, are on the page.
    text = whole_page_text(page)
    assert "838" in text and "11,979" in text

    # 1993-94 only: no playoff row at all (the screen's note replaces the figure), and no error.
    only_1993 = share_of_shots_by_type(engine, 1993, 1993)
    assert "Playoffs" not in set(only_1993["season_type"])
    assert not math.isnan(float(only_1993["value"].iloc[0]))


# ---- AC-31: the seasons whose playoff games are missing ---------------------

def test_ac31_section4_missing_playoff_seasons_marked(page):
    """Five playoff seasons (and 2012-13) are gaps: no value, no line through, no zero, and marked."""
    expected_marks = sorted(NO_PLAYOFFS + [MISSING_SEASON])
    for number in (SHARE_CHART, ACCURACY_CHART):
        lines, notes, dotted = season_lines(page, number)
        playoffs, regular = pick(lines, "playoff"), pick(lines, "regular")
        for season in NO_PLAYOFFS:
            assert season in playoffs, f"{season}: no slot on the playoff line, so no gap is drawn"
            assert playoffs[season] is None, f"{season}: the playoff value must be empty, not a number"
            assert regular[season] is not None, f"{season}: the regular season is in the data"
        assert playoffs[MISSING_SEASON] is None and regular[MISSING_SEASON] is None
        assert len(playoffs) == len(regular) == 38  # 37 seasons plus the empty 2012-13 slot
        # Each missing season is flagged by a dotted line, and the note below the axis names it.
        assert dotted == expected_marks
        note = " ".join(notes).lower()
        assert "missing" in note and "playoff" in note
        for label in ("1993-94", "1995-96", "1999-00", "2001-02", "2005-06", "2012-13"):
            assert label in note, f"{label} is not named as missing"
