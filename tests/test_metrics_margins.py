"""Issue #13: the shorter-line comparison, winning margins and 20-point games
by season, and the three-point gap bands (AC-5, AC-12, AC-13).

Each test checks that every figure from the dashboard's function equals one
built from an independent query, and that the figures the spec names show the
spec's values.

The independent query takes a different road from the dashboard: it returns
one plain row per game, and the margins, periods and bands are worked out
here, with the winner taken from the win/loss letter.
"""

import pandas as pd
import pytest

from dashboard.metrics import (
    margins_by_season,
    margins_by_three_point_gap,
    read_sql,
    shorter_line_periods,
)

INDEPENDENT_GAMES = """
SELECT CAST(RIGHT(season_id, 4) AS int) AS season, season_type,
       CASE WHEN wl_home = 'W' THEN pts_home - pts_away
            ELSE pts_away - pts_home END AS margin,
       fg3m_home, fg3m_away,
       fg3a_home + fg3a_away AS fg3a, fga_home + fga_away AS fga
FROM game
WHERE season_type IN ('Regular Season', 'Playoffs')
  AND CAST(RIGHT(season_id, 4) AS int) BETWEEN 1985 AND 2022
"""


@pytest.fixture(scope="module")
def games(engine):
    return read_sql(engine, INDEPENDENT_GAMES)


def check_margins(row, games):
    """One row of margin figures equals the same figures from these games."""
    assert int(row["games"]) == len(games)
    assert float(row["average_margin"]) == pytest.approx(games["margin"].mean(), rel=1e-9)
    assert float(row["lopsided_share"]) == pytest.approx((games["margin"] >= 20).mean(), rel=1e-9)


def shown(row):
    """Average margin and lopsided share as the spec writes them."""
    return round(float(row["average_margin"]), 1), round(float(row["lopsided_share"]) * 100, 1)


def test_ac5_shorter_line_periods_reconcile(engine, games):
    figures = shorter_line_periods(engine)
    assert list(figures["period"]) == ["before", "during", "after"]
    years = {"before": (1991, 1993), "during": (1994, 1996), "after": (1997, 1999)}
    for _, row in figures.iterrows():
        first, last = years[row["period"]]
        assert (int(row["first_season"]), int(row["last_season"])) == (first, last)
        in_period = games[games["season"].between(first, last)]
        assert float(row["value"]) == pytest.approx(
            in_period["fg3a"].sum() / in_period["fga"].sum(), rel=1e-9
        )
    assert [round(float(v) * 100, 1) for v in figures["value"]] == [10.3, 20.2, 16.5]


def test_ac12_margin_and_lopsided_by_season_reconcile(engine, games):
    figures = margins_by_season(engine)
    regular = set(games.loc[games["season_type"] == "Regular Season", "season"])
    assert list(figures["season"]) == sorted(regular)
    assert len(figures) == 37 and 2012 not in regular
    for _, row in figures.iterrows():
        check_margins(row, games[games["season"] == row["season"]])
    by_season = figures.set_index("season")
    assert shown(by_season.loc[1985]) == (10.8, 12.8)
    assert shown(by_season.loc[2022]) == (11.2, 15.6)


def test_ac13_gap_bands_reconcile(engine, games):
    figures = margins_by_three_point_gap(engine)
    assert list(figures["band"]) == ["0 to 2", "3 to 5", "6 or more"]
    gap = (games["fg3m_home"] - games["fg3m_away"]).abs()
    band = pd.cut(gap, [-1, 2, 5, float("inf")], labels=list(figures["band"]))
    for _, row in figures.iterrows():
        check_margins(row, games[band == row["band"]])
    assert [(int(r["games"]), *shown(r)) for _, r in figures.iterrows()] == [
        (22760, 10.4, 11.8),
        (14702, 10.9, 14.2),
        (7447, 13.8, 25.1),
    ]
    assert figures["games"].sum() == len(games) == 44909
