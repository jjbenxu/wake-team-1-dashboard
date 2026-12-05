"""Issue #19: section 2, "Whether three-point shooting wins", charts and tiles
(AC-6, AC-7, AC-11, AC-22, plus AC-19 for the missing 2012-13 season).

Each test opens the real page (views/wins.py) with the season fixed at
2022-23 and reads what it shows: the headline, the four number tiles and the
three charts, in the order design.md draws them:

    chart 1  win share by accuracy:  top five / rest of the league / bottom five
    chart 2  win share by attempts:  top five / rest of the league / bottom five
    chart 3  win share of the team that made more three-pointers

Every line on screen is checked against an independent SQL answer, season by
season, and the seasons the spec names are checked against the spec's values.
A season is named by the year it started (2022 is 2022-23).
"""

import base64
import json
import math
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from dashboard.metrics import read_sql
from test_metrics_groups import INDEPENDENT_TEAM_SEASONS, independent_groups

ROOT = Path(__file__).resolve().parent.parent
MISSING_SEASON = 2012  # 2012-13: no regular season in the data

# The more-threes figure, built straight from the game table in one pass.
INDEPENDENT_MORE_THREES = """
SELECT RIGHT(season_id, 4)::int AS season,
       AVG(CASE WHEN (fg3m_home > fg3m_away AND wl_home = 'W')
                  OR (fg3m_away > fg3m_home AND wl_away = 'W') THEN 1.0 ELSE 0.0 END) AS value,
       COUNT(*) AS games
FROM game
WHERE season_type IN ('Regular Season', 'Playoffs')
  AND RIGHT(season_id, 4)::int BETWEEN 1985 AND 2022
  AND fg3m_home <> fg3m_away
  AND RIGHT(season_id, 4) IN (SELECT RIGHT(season_id, 4) FROM game
                              WHERE season_type = 'Regular Season')
GROUP BY RIGHT(season_id, 4)::int
ORDER BY 1
"""


# ---- reading the page ------------------------------------------------------

@pytest.fixture(scope="module")
def page(engine):
    """The section 2 page, run once, from the project folder."""
    import os

    here = os.getcwd()
    os.chdir(ROOT)
    try:
        app = AppTest.from_file(str(ROOT / "views" / "wins.py"), default_timeout=60).run()
    finally:
        os.chdir(here)
    assert not app.exception, app.exception
    return app


@pytest.fixture(scope="module")
def team_seasons(engine):
    return read_sql(engine, INDEPENDENT_TEAM_SEASONS)


def _numbers(raw):
    """Plotly sends long number lists packed as {'dtype', 'bdata'}; unpack them."""
    if isinstance(raw, dict) and "bdata" in raw:
        return np.frombuffer(base64.b64decode(raw["bdata"]), dtype=np.dtype(raw["dtype"])).tolist()
    return list(raw)


def read_chart(element):
    """One chart as {line name: {season: value or None}} (None where the line has a gap)."""
    spec = json.loads(element.proto.spec)
    lines = {}
    for trace in spec["data"]:
        xs, ys = _numbers(trace["x"]), _numbers(trace["y"])
        lines[trace["name"]] = {
            int(x): (None if y is None or math.isnan(y) else float(y)) for x, y in zip(xs, ys)
        }
    notes = [a["text"] for a in spec["layout"].get("annotations", [])]
    return lines, notes


def charts_on(page):
    found = page.get("plotly_chart")
    assert len(found) == 3, f"section 2 shows {len(found)} charts, design.md draws 3 (Issue #19)"
    return [read_chart(c) for c in found]


def tiles_on(page):
    assert len(page.metric) == 4, f"section 2 shows {len(page.metric)} tiles, design.md draws 4 (Issue #19)"
    return page.metric


def pick(lines, first_word):
    """The line whose name starts with 'top', 'all' (All other teams) or 'bottom'."""
    matches = [v for name, v in lines.items() if name.lower().startswith(first_word)]
    assert len(matches) == 1, f"expected one '{first_word}...' line, found {list(lines)}"
    return matches[0]


def points(value):
    """A share written as the screen writes it: 0.585 -> 58.5."""
    return round(value * 100, 1)


def check_line_reconciles(line, team_seasons, measure, group):
    """Every season of a drawn line equals won / played from the independent query."""
    expected = independent_groups(team_seasons, measure, group, "won", "played")
    drawn = {s: v for s, v in line.items() if v is not None}
    assert sorted(drawn) == sorted(expected)
    for season, (won, played) in expected.items():
        assert drawn[season] == pytest.approx(won / played, rel=1e-9), (measure, group, season)


# ---- the acceptance tests the Issue names ----------------------------------

def test_ac6_section2_accuracy_lines(page, team_seasons):
    chart, _ = charts_on(page)[0]
    top, rest = pick(chart, "top"), pick(chart, "all")
    # AC-6: 58.5% and 48.3% in 2022-23, 68.8% and 46.2% in 2015-16
    assert (points(top[2022]), points(rest[2022])) == (58.5, 48.3)
    assert (points(top[2015]), points(rest[2015])) == (68.8, 46.2)
    check_line_reconciles(top, team_seasons, "accuracy", "top")
    check_line_reconciles(rest, team_seasons, "accuracy", "rest")
    # The headline and the first tile say the same thing for 2022-23.
    takeaway = page.subheader[0].value
    assert "58.5%" in takeaway and "48.3%" in takeaway
    tile = tiles_on(page)[0]
    assert tile.value == "58.5%" and "48.3%" in tile.delta
    assert tile.delta.startswith(f"+{(top[2022] - rest[2022]) * 100:.1f} pts")


def test_ac7_section2_attempts_lines(page, team_seasons):
    chart, _ = charts_on(page)[1]
    top, rest = pick(chart, "top"), pick(chart, "all")
    # AC-7: 57.1% and 48.6% in 2022-23, 63.7% and 47.3% in 2015-16
    assert (points(top[2022]), points(rest[2022])) == (57.1, 48.6)
    assert (points(top[2015]), points(rest[2015])) == (63.7, 47.3)
    check_line_reconciles(top, team_seasons, "attempts", "top")
    check_line_reconciles(rest, team_seasons, "attempts", "rest")
    tile = tiles_on(page)[1]
    assert tile.value == "57.1%" and "48.6%" in tile.delta
    assert tile.delta.startswith(f"+{(top[2022] - rest[2022]) * 100:.1f} pts")


def test_ac11_section2_more_threes_line(page, engine):
    (line,) = charts_on(page)[2][0].values()
    # AC-11: 42.8% in 1985-86 (685 games) and 66.9% in 2022-23 (1,223 games)
    assert (points(line[1985]), points(line[2022])) == (42.8, 66.9)
    independent = read_sql(engine, INDEPENDENT_MORE_THREES).set_index("season")
    games = independent["games"]
    assert (int(games[1985]), int(games[2022])) == (685, 1223)
    drawn = {s: v for s, v in line.items() if v is not None}
    assert sorted(drawn) == list(independent.index)
    for season, row in independent.iterrows():
        assert drawn[season] == pytest.approx(float(row["value"]), rel=1e-9), season
    tile = tiles_on(page)[3]
    assert tile.value == "66.9%" and "42.8%" in tile.delta
    assert tile.delta.startswith(f"+{(line[2022] - line[1985]) * 100:.1f} pts")


def test_ac22_section2_bottom_five_lines(page, team_seasons):
    accuracy, _ = charts_on(page)[0]
    attempts, _ = charts_on(page)[1]
    bottom_accuracy, bottom_attempts = pick(accuracy, "bottom"), pick(attempts, "bottom")
    # AC-22: by accuracy 38.0% (2022-23) and 45.9% (2015-16); by attempts 48.8% and 48.3%
    assert (points(bottom_accuracy[2022]), points(bottom_accuracy[2015])) == (38.0, 45.9)
    assert (points(bottom_attempts[2022]), points(bottom_attempts[2015])) == (48.8, 48.3)
    check_line_reconciles(bottom_accuracy, team_seasons, "accuracy", "bottom")
    check_line_reconciles(bottom_attempts, team_seasons, "attempts", "bottom")
    tile = tiles_on(page)[2]
    assert tile.value == "38.0%"
    # compared with the rest of the league in 2022-23 (48.3%, AC-6)
    rest = pick(accuracy, "all")
    assert "48.3%" in tile.delta
    assert tile.delta.startswith(f"-{(rest[2022] - bottom_accuracy[2022]) * 100:.1f} pts")


# ---- the two extra checks asked for at the start of the Issue --------------

def test_ac19_section2_charts_mark_2012_13_missing(page):
    """2012-13 has no value on any of the three charts: a gap, no zero, and a note."""
    for chart, notes in charts_on(page):
        assert chart, "chart has no lines"
        for name, line in chart.items():
            assert MISSING_SEASON in line, f"{name}: 2012-13 has no slot, so no gap is drawn"
            assert line[MISSING_SEASON] is None, f"{name}: 2012-13 must be empty, not a number"
            assert len(line) == 38  # 37 seasons plus the empty 2012-13 slot
        assert "Missing from the data" in " ".join(notes)


def test_ac6_rest_of_league_includes_the_bottom_five(page, team_seasons):
    """"The rest of the league" is every team outside the top five, bottom five included."""
    for chart_number, measure in ((0, "accuracy"), (1, "attempts")):
        rest = pick(charts_on(page)[chart_number][0], "all")
        rank = team_seasons[f"{measure}_rank"]
        for season in (2022, 2015):
            teams = team_seasons[team_seasons["season"] == season]
            outside_top = teams[rank[teams.index] > 5]
            assert rest[season] == pytest.approx(
                outside_top["won"].sum() / outside_top["played"].sum(), rel=1e-9
            )
            # Leaving the bottom five out would give a different number.
            middle = teams[(rank[teams.index] > 5) & (rank[teams.index] <= teams["teams"] - 5)]
            assert rest[season] != pytest.approx(middle["won"].sum() / middle["played"].sum(), rel=1e-9)


# ---- added at the Design Lead's request (style rule: accent = the line the headline is about) ----

def test_section2_highlighted_line_uses_the_accent_color(page):
    """Top five (charts 1 and 2) and the more-threes line (chart 3) are accent; the rest are not."""
    from dashboard.charts import ACCENT

    def colors(element):
        spec = json.loads(element.proto.spec)
        return {t["name"]: t["line"]["color"].lower() for t in spec["data"]}

    found = page.get("plotly_chart")
    for chart in found[:2]:
        drawn = colors(chart)
        assert drawn[next(n for n in drawn if n.lower().startswith("top"))] == ACCENT.lower()
        others = [c for n, c in drawn.items() if not n.lower().startswith("top")]
        assert others and all(c != ACCENT.lower() for c in others), "comparison lines must be gray"
    (only,) = colors(found[2]).values()
    assert only == ACCENT.lower()


def test_section2_lines_are_listed_top_rest_bottom(page):
    """design.md: 'top five / all other teams / bottom five', in that order on charts 1 and 2."""
    for chart in page.get("plotly_chart")[:2]:
        names = [t["name"].lower() for t in json.loads(chart.proto.spec)["data"]]
        assert [n.split()[0] for n in names] == ["top", "all", "bottom"], names


# ---- Issue #20: the four team tables for the default season (AC-8, AC-27) ----
#
# design.md draws four small tables under the charts, in this order:
#     top five by accuracy       | top five by attempts per game
#     bottom five by accuracy    | bottom five by attempts per game
# each with the columns Team | Measure | Won | Played. Accuracy is written
# as a percent with one decimal ("38.7%"), attempts as a number with one
# decimal ("43.2"). Bottom five run lowest first.

from test_metrics_teams import independent_ranking

TABLE_COLUMNS = ["Team", "Measure", "Won", "Played"]
TABLE_ORDER = [("accuracy", "top"), ("attempts", "top"), ("accuracy", "bottom"), ("attempts", "bottom")]

# The spec's values for 2022-23: (team, measure as shown, won, played).
SPEC_TABLES = {
    ("accuracy", "top"): [
        ("Philadelphia 76ers", "38.7%", 54, 82), ("Golden State Warriors", "38.5%", 44, 82),
        ("LA Clippers", "38.1%", 44, 82), ("Denver Nuggets", "37.9%", 53, 82),
        ("Brooklyn Nets", "37.8%", 45, 82)],
    ("attempts", "top"): [
        ("Golden State Warriors", "43.2", 44, 82), ("Boston Celtics", "42.6", 57, 82),
        ("Dallas Mavericks", "41.0", 38, 82), ("Milwaukee Bucks", "40.3", 58, 82),
        ("Utah Jazz", "37.8", 37, 82)],
    ("accuracy", "bottom"): [
        ("Houston Rockets", "32.7%", 22, 82), ("Charlotte Hornets", "33.0%", 27, 82),
        ("Toronto Raptors", "33.5%", 41, 82), ("Miami Heat", "34.4%", 44, 82),
        ("San Antonio Spurs", "34.5%", 22, 82)],
    ("attempts", "bottom"): [
        ("Chicago Bulls", "28.9", 40, 82), ("New Orleans Pelicans", "30.1", 42, 82),
        ("Atlanta Hawks", "30.5", 41, 82), ("Orlando Magic", "31.1", 34, 82),
        ("Los Angeles Lakers", "31.2", 43, 82)],
}


def tables_on(page):
    found = page.dataframe
    assert len(found) == 4, f"section 2 shows {len(found)} team tables, design.md draws 4 (Issue #20)"
    return [t.value for t in found]


def rows_of(table):
    assert list(table.columns) == TABLE_COLUMNS, list(table.columns)
    return [(str(r.Team), str(r.Measure), int(r.Won), int(r.Played)) for r in table.itertuples()]


def written(measure, value):
    return f"{value * 100:.1f}%" if measure == "accuracy" else f"{value:.1f}"


def test_ac8_tables_order_and_values(page):
    """The two top-five tables list the spec's teams, in the spec's order, with its figures."""
    tables = tables_on(page)
    for key in (("accuracy", "top"), ("attempts", "top")):
        assert rows_of(tables[TABLE_ORDER.index(key)]) == SPEC_TABLES[key], key


def test_ac8_top_five_tables_reconcile_to_the_games(page, engine):
    """Each top-five table equals the independent season ranking, best first."""
    tables = tables_on(page)
    for key in (("accuracy", "top"), ("attempts", "top")):
        measure = key[0]
        expected = [(name, written(measure, value), won, played)
                    for _, name, value, won, played in independent_ranking(engine, 2022, measure)[:5]]
        assert rows_of(tables[TABLE_ORDER.index(key)]) == expected, key


def test_ac27_bottom_five_tables(page):
    """The two bottom-five tables list the spec's teams, lowest first, with its figures."""
    tables = tables_on(page)
    for key in (("accuracy", "bottom"), ("attempts", "bottom")):
        assert rows_of(tables[TABLE_ORDER.index(key)]) == SPEC_TABLES[key], key


def test_ac27_bottom_five_tables_reconcile_to_the_games(page, engine):
    """Each bottom-five table equals the independent season ranking read from the other end."""
    tables = tables_on(page)
    for key in (("accuracy", "bottom"), ("attempts", "bottom")):
        measure = key[0]
        ranking = independent_ranking(engine, 2022, measure)
        expected = [(name, written(measure, value), won, played)
                    for _, name, value, won, played in ranking[::-1][:5]]
        assert rows_of(tables[TABLE_ORDER.index(key)]) == expected, key


def test_all_three_charts_carry_the_shorter_line_band(page):
    """design.md: the band label is on every trend chart, above the plot area."""
    for _, notes in charts_on(page):
        assert "League moved the line in, 1994-95 to 1996-97" in notes, notes


def test_chart_end_labels_on_the_page_do_not_overlap(page):
    """Chart 1 ends at 48.8% and 48.6%: their labels must be apart."""
    for chart in page.get("plotly_chart")[:2]:
        spec = json.loads(chart.proto.spec)
        ends = sorted(a["y"] for a in spec["layout"]["annotations"] if a.get("xanchor") == "left"
                      and a.get("yref") != "paper")
        span = max(max(_numbers(t["y"])) for t in spec["data"]) - min(min(_numbers(t["y"])) for t in spec["data"])
        assert all(b - a >= 0.07 * span - 1e-9 for a, b in zip(ends, ends[1:])), ends


# ---- Issue #23: the Season filter (AC-9, AC-10) ----------------------------
#
# design.md: a Season select box in the sidebar, 37 seasons, default 2022-23,
# 2012-13 not offered. It moves the tiles and the four tables only; the
# season-by-season charts never move. Each test opens its own copy of the page,
# so a picked season never leaks into the tests above.

# Every season that has a regular season, from 1985-86 on, straight from the games.
INDEPENDENT_SEASONS = """
SELECT DISTINCT RIGHT(season_id, 4)::int AS season
FROM game
WHERE season_type = 'Regular Season' AND RIGHT(season_id, 4)::int BETWEEN 1985 AND 2022
ORDER BY 1
"""


def season_text(start):
    """A season as the screen writes it: 2015 -> '2015-16'."""
    return f"{start}-{(start + 1) % 100:02d}"


def season_filter(app):
    found = app.sidebar.selectbox
    assert len(found) == 1 and found[0].label == "Season", (
        "section 2 should have one 'Season' select box in the sidebar (Issue #23)")
    return found[0]


def open_and_pick(start=None):
    """A fresh section 2 page, with this season picked in the filter (None: leave the default)."""
    import os

    here = os.getcwd()
    os.chdir(ROOT)
    try:
        app = AppTest.from_file(str(ROOT / "views" / "wins.py"), default_timeout=60).run()
        if start is not None:
            box = season_filter(app)
            box.select_index(list(box.options).index(season_text(start))).run()
    finally:
        os.chdir(here)
    assert not app.exception, app.exception
    return app


def test_ac9_pick_2015_changes_tables_only(engine):
    before = open_and_pick()
    after = open_and_pick(2015)
    # AC-9: the Golden State Warriors lead both lists, with 73 of 82 won
    tables = tables_on(after)
    assert rows_of(tables[TABLE_ORDER.index(("accuracy", "top"))])[0] == (
        "Golden State Warriors", "41.6%", 73, 82)
    assert rows_of(tables[TABLE_ORDER.index(("attempts", "top"))])[0] == (
        "Golden State Warriors", "31.6", 73, 82)
    # The tiles and the labels above them and the tables follow the season too.
    assert [t.value for t in tiles_on(after)] == ["68.8%", "63.7%", "45.9%", "64.0%"]
    labels = " ".join(str(e.value) for e in list(after.markdown) + list(after.caption))
    assert "Win share in 2015-16" in labels
    assert "The teams behind the lines, 2015-16" in labels
    # AC-9: the season-by-season figures of AC-6, AC-7 and AC-11 do not change.
    assert charts_on(after) == charts_on(before)
    # The filter moves the tiles and tables only (Issue #23): the headline stays.
    assert after.subheader[0].value == before.subheader[0].value


def test_ac9_picked_season_reconciles_to_the_games(engine, team_seasons):
    """Every tile and table figure for 2015-16 equals an independent SQL answer."""
    app = open_and_pick(2015)
    tables = tables_on(app)
    for key in TABLE_ORDER:
        measure, end = key
        ranking = independent_ranking(engine, 2015, measure)
        five = ranking[:5] if end == "top" else ranking[::-1][:5]
        expected = [(name, written(measure, value), won, played)
                    for _, name, value, won, played in five]
        assert rows_of(tables[TABLE_ORDER.index(key)]) == expected, key

    def share(measure, group):
        won, played = independent_groups(team_seasons, measure, group, "won", "played")[2015]
        return won / played

    threes = read_sql(engine, INDEPENDENT_MORE_THREES).set_index("season")["value"].astype(float)
    wanted = [  # (tile figure, what the tile compares it against)
        (share("accuracy", "top"), share("accuracy", "rest")),
        (share("attempts", "top"), share("attempts", "rest")),
        (share("accuracy", "bottom"), share("accuracy", "rest")),
        (threes[2015], threes[1985]),
    ]
    for tile, (value, against) in zip(tiles_on(app), wanted):
        assert tile.value == f"{value * 100:.1f}%", tile.label
        assert tile.delta.startswith(f"{(value - against) * 100:+.1f} pts"), tile.label
        assert f"{against * 100:.1f}%" in tile.delta, tile.label


def test_ac10_filter_offers_37_seasons_no_2012(engine):
    box = season_filter(open_and_pick())
    offered = list(box.options)
    assert len(offered) == 37
    assert "2012-13" not in offered
    independent = read_sql(engine, INDEPENDENT_SEASONS)["season"]
    assert sorted(offered) == sorted(season_text(int(s)) for s in independent)
    # Default 2022-23 (design.md).
    assert offered[box.index] == "2022-23"
