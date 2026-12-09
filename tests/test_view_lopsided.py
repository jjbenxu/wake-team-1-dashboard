"""Issue #21: section 3, "Whether games are more lopsided", charts and tiles
(AC-12, AC-13, AC-19, AC-23).

Each test opens the real page (views/lopsided.py) and reads what it shows: the
headline, the three number tiles and the five charts, in the order design.md
draws them:

    chart 1  average winning margin by season          (trend_line)
    chart 2  share of games won by 20+ points by season (trend_line)
    chart 3  lopsided share by three-point gap band     (ranked_bar)
    chart 4  share of wins by 20+: top five by accuracy vs all other teams
    chart 5  share of wins by 20+: top five by attempts vs all other teams

Every figure on screen is checked against an independent SQL answer, and the
values the spec names are checked against the spec. A season is named by the
year it started (2022 is 2022-23).

Asked for by the team at the start of the Issue:
  * the shorter-line band is on every section 3 trend chart (design.md);
  * the comparison group is labeled "All other teams", as in section 2;
  * 2012-13 is marked missing on every section 3 trend chart, not just one.
"""

import json
import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from dashboard.metrics import read_sql
from test_metrics_groups import INDEPENDENT_TEAM_SEASONS, independent_groups
from test_metrics_margins import INDEPENDENT_GAMES
from test_view_wins import _numbers, pick, points, read_chart

ROOT = Path(__file__).resolve().parent.parent
MISSING_SEASON = 2012  # 2012-13: no regular season in the data
BAND_LABEL = "League moved the line in, 1994-95 to 1996-97"
TREND_CHARTS = (0, 1, 3, 4)  # the charts with seasons along the bottom


# ---- reading the page ------------------------------------------------------

@pytest.fixture(scope="module")
def page(engine):
    """The section 3 page, run once, from the project folder."""
    here = os.getcwd()
    os.chdir(ROOT)
    try:
        app = AppTest.from_file(str(ROOT / "views" / "lopsided.py"), default_timeout=60).run()
    finally:
        os.chdir(here)
    assert not app.exception, app.exception
    return app


@pytest.fixture(scope="module")
def games(engine):
    """One plain row per game in scope, the margin taken from the win/loss letter."""
    return read_sql(engine, INDEPENDENT_GAMES)


@pytest.fixture(scope="module")
def team_seasons(engine):
    return read_sql(engine, INDEPENDENT_TEAM_SEASONS)


def charts_on(page):
    found = page.get("plotly_chart")
    assert len(found) == 5, f"section 3 shows {len(found)} charts, design.md draws 5 (Issue #21)"
    return found


def line_chart(page, number):
    """One of the four season-by-season charts as ({line name: {season: value}}, notes)."""
    assert number in TREND_CHARTS
    return read_chart(charts_on(page)[number])


def tiles_on(page):
    assert len(page.metric) == 3, f"section 3 shows {len(page.metric)} tiles, design.md draws 3 (Issue #21)"
    return page.metric


def one_line(chart):
    """The only line of a single-line chart."""
    (line,) = chart.values()
    return line


def drawn(line):
    return {s: v for s, v in line.items() if v is not None}


def whole_page_text(page):
    """Every piece of words on the page: headline, captions, tiles, chart labels."""
    parts = [e.value for e in page.subheader] + [e.value for e in page.caption]
    parts += [e.value for e in page.markdown] + [e.value for e in page.title]
    for tile in page.metric:
        parts += [tile.label, tile.value, tile.delta or ""]
    for chart in page.get("plotly_chart"):
        spec = json.loads(chart.proto.spec)
        parts += [t.get("name") or "" for t in spec["data"]]
        parts += [a["text"] for a in spec["layout"].get("annotations", [])]
    return "\n".join(parts)


# ---- AC-12: margin and lopsided share by season -----------------------------

def test_ac12_section3_margin_and_lopsided(page, games):
    margin = one_line(line_chart(page, 0)[0])
    lopsided = one_line(line_chart(page, 1)[0])
    # AC-12: 10.8 points and 12.8% in 1985-86, 11.2 points and 15.6% in 2022-23
    assert (round(margin[1985], 1), round(margin[2022], 1)) == (10.8, 11.2)
    assert (points(lopsided[1985]), points(lopsided[2022])) == (12.8, 15.6)
    # Every season drawn equals the independent per-game answer (2012-13 has no value).
    in_seasons = games[games["season"] != MISSING_SEASON]
    by_season = in_seasons.groupby("season")["margin"]
    expected_margin = by_season.mean()
    expected_share = by_season.apply(lambda m: (m >= 20).mean())
    assert sorted(drawn(margin)) == list(expected_margin.index) == sorted(drawn(lopsided))
    for season in expected_margin.index:
        assert margin[season] == pytest.approx(expected_margin[season], rel=1e-9), season
        assert lopsided[season] == pytest.approx(expected_share[season], rel=1e-9), season
    # The headline and the first two tiles say the same thing.
    takeaway = page.subheader[0].value
    assert "12.8%" in takeaway and "15.6%" in takeaway
    margin_tile, share_tile, _ = tiles_on(page)
    assert margin_tile.value == "11.2" and "10.8" in margin_tile.delta
    assert margin_tile.delta.startswith(f"+{margin[2022] - margin[1985]:.1f}")
    assert share_tile.value == "15.6%" and "12.8%" in share_tile.delta
    assert share_tile.delta.startswith(f"+{(lopsided[2022] - lopsided[1985]) * 100:.1f} pts")


# ---- AC-13: the three gap bands ---------------------------------------------

def band_of(gap):
    return "0 to 2" if gap <= 2 else "3 to 5" if gap <= 5 else "6 or more"


def read_bars(page):
    """The bar chart as {band: (bar value, full label)}; the band is found in the label."""
    spec = json.loads(charts_on(page)[2].proto.spec)
    (trace,) = spec["data"]
    assert trace["type"] == "bar" and trace["orientation"] == "h"
    bars = {}
    for label, value in zip(trace["y"], _numbers(trace["x"])):
        for band, aliases in (("0 to 2", ("0 to 2",)), ("3 to 5", ("3 to 5",)),
                              ("6 or more", ("6 or more", "6+"))):
            if any(a in label for a in aliases):
                bars[band] = (float(value), label)
    assert sorted(bars) == ["0 to 2", "3 to 5", "6 or more"], trace["y"]
    return bars


def test_ac13_section3_gap_bars(page, games):
    bars = read_bars(page)
    banded = games.assign(band=(games["fg3m_home"] - games["fg3m_away"]).abs().map(band_of))
    # AC-13: games, average margin, share won by 20+ in each band
    spec = {"0 to 2": (22760, 10.4, 11.8), "3 to 5": (14702, 10.9, 14.2), "6 or more": (7447, 13.8, 25.1)}
    assert len(games) == 44909
    for band, (count, margin, share) in spec.items():
        rows = banded[banded["band"] == band]["margin"]
        assert len(rows) == count, band
        value, label = bars[band]
        assert points(value) == share, band
        assert value == pytest.approx((rows >= 20).mean(), rel=1e-9), band
        # the average margin is written in the bar's label, to one decimal
        assert f"{margin:.1f}" in label and f"{rows.mean():.1f}" in label, label
        # the number of games in the band is written in the label too (AC-13)
        assert f"{count:,} games" in label, label
    # The third tile: out-made by 6+, against 0 to 2 (design.md).
    tile = tiles_on(page)[2]
    assert tile.value == "25.1%" and "11.8%" in tile.delta and "0 to 2" in tile.delta
    delta = (bars["6 or more"][0] - bars["0 to 2"][0]) * 100
    assert tile.delta.startswith(f"+{delta:.1f} pts")
    assert "25.1%" in page.subheader[0].value


# ---- AC-19 (tested once here; the mark comes from charts.py) ----------------

def test_ac19_2012_marked_missing(page):
    """2012-13 has no value on any section 3 trend chart: a gap, no zero, and a note."""
    for number in TREND_CHARTS:
        chart, notes = line_chart(page, number)
        assert chart, f"chart {number + 1} has no lines"
        for name, line in chart.items():
            assert MISSING_SEASON in line, f"chart {number + 1}, {name!r}: no 2012-13 slot, so no gap is drawn"
            assert line[MISSING_SEASON] is None, f"chart {number + 1}, {name!r}: 2012-13 must be empty"
            assert len(line) == 38  # 37 seasons plus the empty 2012-13 slot
        assert "Missing from the data" in " ".join(notes), f"chart {number + 1} does not flag 2012-13"


# ---- AC-23: share of wins by 20+, top five against all other teams ----------

def test_ac23_section3_lopsided_wins(page, team_seasons):
    # AC-23: (top five, all other teams) in 2022-23 and in 2015-16
    expected = {
        3: ("accuracy", (16.7, 15.4), (17.0, 13.4)),
        4: ("attempts", (17.1, 15.3), (18.0, 13.2)),
    }
    for number, (measure, in_2022, in_2015) in expected.items():
        chart, _ = line_chart(page, number)
        top, rest = pick(chart, "top"), pick(chart, "all")
        assert (points(top[2022]), points(rest[2022])) == in_2022, measure
        assert (points(top[2015]), points(rest[2015])) == in_2015, measure
        for line, group in ((top, "top"), (rest, "rest")):
            totals = independent_groups(team_seasons, measure, group, "big_wins", "won")
            assert sorted(drawn(line)) == sorted(totals), (measure, group)
            for season, (big, wins) in totals.items():
                assert line[season] == pytest.approx(big / wins, rel=1e-9), (measure, group, season)
            if (measure, group) == ("accuracy", "top"):
                assert totals[2022] == (40, 240)  # 40 of 240 wins


# ---- the three extra checks asked for at the start of the Issue -------------

def test_section3_trend_charts_carry_the_shorter_line_band(page):
    """design.md: the band and its label are on every section 3 trend chart."""
    for number in TREND_CHARTS:
        chart = charts_on(page)[number]
        _, notes = read_chart(chart)
        assert BAND_LABEL in notes, f"chart {number + 1} has no shorter-line band label: {notes}"
        shapes = json.loads(chart.proto.spec)["layout"].get("shapes", [])
        assert any(s.get("type") == "rect" and s["x0"] < 1994 and s["x1"] > 1996 for s in shapes), (
            f"chart {number + 1} does not shade 1994-95 to 1996-97")


def test_section3_comparison_group_is_called_all_other_teams(page):
    """Charts 4 and 5 name the lines 'Top five' and 'All other teams', in that order,
    and the caption says what the group is, as in section 2."""
    for number in (3, 4):
        chart, _ = line_chart(page, number)
        assert list(chart) == ["Top five", "All other teams"], list(chart)
    everything = whole_page_text(page)
    assert "rest of the league" not in everything.lower()
    captions = " ".join(c.value for c in page.caption).lower()
    assert "all other teams" in captions
    assert "outside the top five" in captions and "bottom five" in captions


def test_section3_top_five_is_the_accent_line(page):
    """The top five (what the headline is about) is the accent color; all other teams are gray."""
    from dashboard.charts import ACCENT

    for number in (3, 4):
        spec = json.loads(charts_on(page)[number].proto.spec)
        colors = {t["name"]: t["line"]["color"].lower() for t in spec["data"]}
        assert colors["Top five"] == ACCENT.lower()
        assert colors["All other teams"] != ACCENT.lower()
