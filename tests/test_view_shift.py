"""Issue #18: section 1, "How far the shift has gone", headline, tiles and charts
(AC-1, AC-2, AC-3, AC-4, AC-5, plus AC-19 for the missing 2012-13 season).

Each test opens the real page (views/shift.py) and reads what it shows: the
headline, the four number tiles and the five charts, in the order design.md
draws them:

    chart 1  three-point share of shots                    (trend_line)
    chart 2  three-point attempts per team per game        (trend_line)
    chart 3  three-point accuracy                          (trend_line)
    chart 4  share of points from three-pointers           (trend_line)
    chart 5  share of shots before / during / after the shorter line (ranked_bar)

Every figure on screen is checked against an independent SQL answer, season by
season, and the seasons the spec names are checked against the spec's values.
A season is named by the year it started (2022 is 2022-23).

Asked for at the start of the Issue:
  * the screen shows exactly 37 seasons on every trend chart, and 2012-13 is
    not one of them (it has no value);
  * no trend line is filled, and none is drawn across the 2012-13 gap.
"""

import json
import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from dashboard.charts import ACCENT
from dashboard.metrics import read_sql
from test_metrics_league import INDEPENDENT_BY_SEASON, SEASONS
from test_metrics_margins import INDEPENDENT_GAMES
from test_view_wins import _numbers, points, read_chart

ROOT = Path(__file__).resolve().parent.parent
MISSING_SEASON = 2012  # 2012-13: no regular season in the data
BAND_LABEL = "League moved the line in, 1994-95 to 1996-97"
TREND_CHARTS = (0, 1, 2, 3)  # the four charts with seasons along the bottom
PERIODS = {"before": (1991, 1993), "during": (1994, 1996), "after": (1997, 1999)}


# ---- reading the page ------------------------------------------------------

@pytest.fixture(scope="module")
def page(engine):
    """The section 1 page, run once, from the project folder."""
    here = os.getcwd()
    os.chdir(ROOT)
    try:
        app = AppTest.from_file(str(ROOT / "views" / "shift.py"), default_timeout=60).run()
    finally:
        os.chdir(here)
    assert not app.exception, app.exception
    return app


@pytest.fixture(scope="module")
def independent(engine):
    return read_sql(engine, INDEPENDENT_BY_SEASON).set_index("season")


@pytest.fixture(scope="module")
def games(engine):
    return read_sql(engine, INDEPENDENT_GAMES)


def charts_on(page):
    found = page.get("plotly_chart")
    assert len(found) == 5, f"section 1 shows {len(found)} charts, design.md draws 5 (Issue #18)"
    return found


def tiles_on(page):
    assert len(page.metric) == 4, f"section 1 shows {len(page.metric)} tiles, design.md draws 4 (Issue #18)"
    return page.metric


def trend(page, number):
    """One trend chart as its single line {season: value or None}, plus its notes."""
    assert number in TREND_CHARTS
    lines, notes = read_chart(charts_on(page)[number])
    assert len(lines) == 1, f"chart {number + 1} should draw one line, found {list(lines)}"
    (line,) = lines.values()
    return line, notes


def drawn(line):
    return {s: v for s, v in line.items() if v is not None}


def bars(page):
    """The shorter-line chart as {bar label: (value, color)}."""
    spec = json.loads(charts_on(page)[4].proto.spec)
    (trace,) = spec["data"]
    labels = list(trace["y"])
    values = _numbers(trace["x"])
    colors = trace["marker"]["color"]
    assert len(labels) == len(values) == len(colors) == 3, labels
    return {label: (float(v), c) for label, v, c in zip(labels, values, colors)}


def check_line_reconciles(line, independent, column):
    """Every season drawn equals the independent query's figure for that season."""
    shown = drawn(line)
    assert sorted(shown) == SEASONS
    for season in SEASONS:
        assert shown[season] == pytest.approx(float(independent.loc[season, column]), rel=1e-9), season


# ---- the acceptance tests the Issue names ----------------------------------

def test_ac1_section1_shows_37_seasons(page, independent):
    line, _ = trend(page, 0)
    # AC-1: 37 seasons, 1985-86 to 2022-23 without 2012-13; 3.8% then, 38.8% now
    assert sorted(drawn(line)) == SEASONS and len(SEASONS) == 37
    assert (points(line[1985]), points(line[2022])) == (3.8, 38.8)
    check_line_reconciles(line, independent, "share_of_shots")
    # The headline and the first tile say the same thing.
    takeaway = page.subheader[0].value
    assert "3.8%" in takeaway and "38.8%" in takeaway
    tile = tiles_on(page)[0]
    assert tile.value == "38.8%" and "3.8%" in tile.delta


def test_ac2_section1_attempts(page, independent):
    line, _ = trend(page, 1)
    # AC-2: 3.4 attempts per team per game in 1985-86, 34.2 in 2022-23
    assert sorted(drawn(line)) == SEASONS
    assert (round(line[1985], 1), round(line[2022], 1)) == (3.4, 34.2)
    check_line_reconciles(line, independent, "attempts_per_game")
    tile = tiles_on(page)[1]
    assert tile.value == "34.2" and "3.4" in tile.delta


def test_ac3_section1_accuracy(page, independent):
    line, _ = trend(page, 2)
    # AC-3: 28.6% in 1985-86, 36.0% in 2022-23
    assert sorted(drawn(line)) == SEASONS
    assert (points(line[1985]), points(line[2022])) == (28.6, 36.0)
    check_line_reconciles(line, independent, "accuracy")
    tile = tiles_on(page)[2]
    assert tile.value == "36.0%" and "28.6%" in tile.delta


def test_ac4_section1_share_of_points(page, independent):
    line, _ = trend(page, 3)
    # AC-4: 2.6% in 1985-86, 32.3% in 2022-23
    assert sorted(drawn(line)) == SEASONS
    assert (points(line[1985]), points(line[2022])) == (2.6, 32.3)
    check_line_reconciles(line, independent, "share_of_points")
    tile = tiles_on(page)[3]
    assert tile.value == "32.3%" and "2.6%" in tile.delta


def test_ac5_section1_shorter_line_bars(page, games):
    shown = bars(page)
    by_period = {}
    for label, (value, color) in shown.items():
        word = next((p for p in PERIODS if p in label.lower()), None)
        assert word, f"bar '{label}' does not say before, during or after"
        by_period[word] = (value, color)
    assert sorted(by_period) == sorted(PERIODS)
    # AC-5: 10.3% before, 20.2% during, 16.5% after
    assert [points(by_period[p][0]) for p in ("before", "during", "after")] == [10.3, 20.2, 16.5]
    # each bar equals the share over every game of its three seasons
    for period, (first, last) in PERIODS.items():
        in_period = games[games["season"].between(first, last)]
        assert by_period[period][0] == pytest.approx(
            in_period["fg3a"].sum() / in_period["fga"].sum(), rel=1e-9
        ), period
    # design.md: "during" is the accent color, the other two are not
    assert by_period["during"][1] == ACCENT
    assert by_period["before"][1] != ACCENT and by_period["after"][1] != ACCENT


# ---- 2012-13: exactly 37 seasons, a gap, nothing filled in -----------------

def test_ac19_section1_exactly_37_seasons_and_2012_13_has_no_value(page):
    """Every trend chart draws the same 37 seasons; 2012-13 has a slot but no value
    (a gap, never a zero), and says "Missing from the data"."""
    for number in TREND_CHARTS:
        line, notes = trend(page, number)
        shown = drawn(line)
        assert len(shown) == 37, f"chart {number + 1} draws {len(shown)} seasons, not 37"
        assert sorted(shown) == SEASONS
        assert MISSING_SEASON not in shown, f"chart {number + 1} has a value for 2012-13"
        assert MISSING_SEASON in line and line[MISSING_SEASON] is None, (
            f"chart {number + 1}: 2012-13 needs an empty slot so a gap is drawn, not a zero")
        assert len(line) == 38  # 37 seasons plus the empty 2012-13 slot
        assert "Missing from the data" in " ".join(notes), f"chart {number + 1} does not mark 2012-13"


def test_section1_lines_are_not_filled_or_connected_across_the_gap(page):
    """No line is joined across 2012-13 and nothing is shaded under a line or over the gap."""
    for number in TREND_CHARTS:
        spec = json.loads(charts_on(page)[number].proto.spec)
        assert spec["data"], f"chart {number + 1} draws nothing"
        for trace in spec["data"]:
            assert trace.get("connectgaps") is not True, (
                f"chart {number + 1} joins the line across the missing season")
            assert trace.get("fill") in (None, "none"), (
                f"chart {number + 1} fills the area under the line: {trace.get('fill')}")
        # the only shaded area is the shorter-line band, and it stays clear of 2012-13
        for shape in spec["layout"].get("shapes", []):
            if shape.get("type") == "rect":
                assert shape["x1"] < MISSING_SEASON or shape["x0"] > MISSING_SEASON, (
                    f"chart {number + 1} shades across 2012-13")


def test_section1_trend_charts_carry_the_shorter_line_band(page):
    """design.md: the band and its label are on every section 1 trend chart."""
    for number in TREND_CHARTS:
        chart = charts_on(page)[number]
        _, notes = read_chart(chart)
        assert BAND_LABEL in notes, f"chart {number + 1} has no shorter-line band label: {notes}"
        shapes = json.loads(chart.proto.spec)["layout"].get("shapes", [])
        assert any(s.get("type") == "rect" and s["x0"] < 1994 and s["x1"] > 1996 for s in shapes), (
            f"chart {number + 1} does not shade 1994-95 to 1996-97")


def test_section1_shorter_line_chart_names_the_missing_playoffs(page):
    """design.md: Q3 carries a note that the playoffs for 1993-94, 1995-96 and 1999-00
    are missing from the data (added after review of #46)."""
    captions = " ".join(c.value for c in page.caption)
    for season in ("1993-94", "1995-96", "1999-00"):
        assert season in captions, f"the shorter-line note does not name {season}"
    assert "missing from the data" in captions
