"""Issue #16: the team with more threes, and playoffs against regular season
(AC-11, AC-14, AC-15, AC-16, AC-28).

Each reconciliation test checks that the dashboard's figure equals an
independent query's answer and the value written in the spec.

The independent queries take a different road from the dashboard: they split
each game into two team rows (home and away), decide the winner from the
recorded result (W or L) and the margin from the recorded plus-minus rather
than the points columns, and drop a season by asking "did it have any
regular-season games?" rather than naming 2012-13. Games where both teams
made the same number of three-pointers are left out of "the team that made
more", and every rate is a total divided by a total, never an average of
game rates.
"""

import math

import pytest

from dashboard.metrics import (
    lopsided_share_by_type,
    more_threes_win_share,
    more_threes_win_share_by_type,
    playoffs_vs_regular_by_season,
    read_sql,
    share_of_shots_by_type,
)

SEASONS = [year for year in range(1985, 2023) if year != 2012]  # 37 seasons
NO_PLAYOFFS = [1993, 1995, 1999, 2001, 2005]  # playoff games missing from the data
DEFAULT_RANGE = (2013, 2022)  # 2013-14 to 2022-23

# Each game as two team rows, with the opponent's three-pointers made beside.
TEAM_ROWS = """
WITH team_rows AS (
  SELECT RIGHT(season_id, 4)::int AS season, season_type,
         wl_home AS wl, plus_minus_home AS plus_minus,
         fg3m_home AS fg3m, fg3a_home AS fg3a, fga_home AS fga,
         fg3m_away AS opp_fg3m
  FROM game
  UNION ALL
  SELECT RIGHT(season_id, 4)::int, season_type,
         wl_away, plus_minus_away,
         fg3m_away, fg3a_away, fga_away,
         fg3m_home
  FROM game
),
in_scope AS (
  SELECT * FROM team_rows
  WHERE season_type IN ('Regular Season', 'Playoffs')
    AND season BETWEEN 1985 AND 2022
)
"""

# One row per team that made more threes: did it win? Ties never appear.
MORE_THREES_BY_SEASON = TEAM_ROWS + """
SELECT season,
       1.0 * SUM(CASE WHEN wl = 'W' THEN 1 ELSE 0 END) / COUNT(*) AS value,
       COUNT(*) AS games
FROM in_scope
WHERE fg3m > opp_fg3m
  AND season IN (SELECT season FROM in_scope
                 GROUP BY season
                 HAVING SUM(CASE WHEN season_type = 'Regular Season' THEN 1 ELSE 0 END) > 0)
GROUP BY season
ORDER BY season
"""

BY_SEASON_AND_TYPE = TEAM_ROWS + """
SELECT season, season_type,
       1.0 * SUM(fg3a) / SUM(fga)  AS share_of_shots,
       1.0 * SUM(fg3m) / SUM(fg3a) AS accuracy
FROM in_scope
GROUP BY season, season_type
"""

RANGE_BY_TYPE = TEAM_ROWS + """
SELECT season_type,
  1.0 * SUM(CASE WHEN fg3m > opp_fg3m AND wl = 'W' THEN 1 ELSE 0 END)
      / SUM(CASE WHEN fg3m > opp_fg3m THEN 1 ELSE 0 END)         AS more_threes,
  SUM(CASE WHEN fg3m > opp_fg3m THEN 1 ELSE 0 END)               AS more_threes_games,
  1.0 * SUM(CASE WHEN wl = 'W' AND plus_minus >= 20 THEN 1 ELSE 0 END)
      / (COUNT(*) / 2)                                           AS lopsided,
  1.0 * SUM(fg3a) / SUM(fga)                                     AS share_of_shots,
  COUNT(*) / 2                                                   AS games
FROM in_scope
WHERE season BETWEEN :first AND :last
GROUP BY season_type
"""


@pytest.fixture(scope="module")
def default_range(engine):
    first, last = DEFAULT_RANGE
    return read_sql(engine, RANGE_BY_TYPE, {"first": first, "last": last}).set_index("season_type")


def _by_type(frame):
    return frame.set_index("season_type")


def _pct(value):
    return round(float(value) * 100, 1)


def _same(a, b):
    return round(float(a), 9) == round(float(b), 9)


def test_ac11_more_threes_win_share_reconciles(engine):
    on_screen = more_threes_win_share(engine)
    independent = read_sql(engine, MORE_THREES_BY_SEASON).set_index("season")

    assert list(on_screen["season"].astype(int)) == SEASONS
    screen = on_screen.set_index(on_screen["season"].astype(int))
    for season in SEASONS:
        assert _same(screen.loc[season, "value"], independent.loc[season, "value"]), f"season {season}"
        assert int(screen.loc[season, "games"]) == int(independent.loc[season, "games"]), f"season {season}"

    assert _pct(screen.loc[1985, "value"]) == 42.8
    assert int(screen.loc[1985, "games"]) == 685
    assert _pct(screen.loc[2022, "value"]) == 66.9
    assert int(screen.loc[2022, "games"]) == 1223


def test_ac14_playoffs_vs_regular_by_season_reconciles(engine):
    on_screen = playoffs_vs_regular_by_season(engine)
    independent = read_sql(engine, BY_SEASON_AND_TYPE).set_index(["season", "season_type"])

    assert list(on_screen["season"].astype(int)) == SEASONS
    screen = on_screen.set_index(on_screen["season"].astype(int))

    # 32 seasons show both; the five without playoff games show no playoff value, not a zero.
    has_playoffs = screen["playoff_share_of_shots"].notna()
    assert int(has_playoffs.sum()) == 32
    assert sorted(screen.index[~has_playoffs]) == NO_PLAYOFFS
    assert screen.loc[NO_PLAYOFFS, "playoff_accuracy"].isna().all()

    for season in SEASONS:
        for prefix, season_type in (("regular", "Regular Season"), ("playoff", "Playoffs")):
            if prefix == "playoff" and season in NO_PLAYOFFS:
                assert (season, season_type) not in independent.index
                continue
            for measure in ("share_of_shots", "accuracy"):
                assert _same(
                    screen.loc[season, f"{prefix}_{measure}"],
                    independent.loc[(season, season_type), measure],
                ), f"{season} {season_type} {measure}"

    assert _pct(screen.loc[2022, "playoff_share_of_shots"]) == 39.3
    assert _pct(screen.loc[2022, "playoff_accuracy"]) == 35.1
    assert _pct(screen.loc[2022, "regular_share_of_shots"]) == 38.7
    assert _pct(screen.loc[2022, "regular_accuracy"]) == 36.1


def test_ac15_more_threes_by_type_default_range(engine, default_range):
    screen = _by_type(more_threes_win_share_by_type(engine, *DEFAULT_RANGE))
    for season_type in ("Playoffs", "Regular Season"):
        assert _same(screen.loc[season_type, "value"], default_range.loc[season_type, "more_threes"])
        assert int(screen.loc[season_type, "games"]) == int(default_range.loc[season_type, "more_threes_games"])
    assert _pct(screen.loc["Playoffs", "value"]) == 67.4
    assert _pct(screen.loc["Regular Season", "value"]) == 65.7


def test_ac16_lopsided_by_type_default_range(engine, default_range):
    screen = _by_type(lopsided_share_by_type(engine, *DEFAULT_RANGE))
    for season_type in ("Playoffs", "Regular Season"):
        assert _same(screen.loc[season_type, "value"], default_range.loc[season_type, "lopsided"])
        assert int(screen.loc[season_type, "games"]) == int(default_range.loc[season_type, "games"])
    assert _pct(screen.loc["Playoffs", "value"]) == 20.0
    assert int(screen.loc["Playoffs", "games"]) == 838
    assert _pct(screen.loc["Regular Season", "value"]) == 16.0
    assert int(screen.loc["Regular Season", "games"]) == 11979


def test_ac28_pooled_share_of_shots_reconciles(engine, default_range):
    screen = _by_type(share_of_shots_by_type(engine, *DEFAULT_RANGE))
    for season_type in ("Playoffs", "Regular Season"):
        assert _same(screen.loc[season_type, "value"], default_range.loc[season_type, "share_of_shots"])
        assert int(screen.loc[season_type, "games"]) == int(default_range.loc[season_type, "games"])
    assert _pct(screen.loc["Playoffs", "value"]) == 36.1
    assert int(screen.loc["Playoffs", "games"]) == 838
    assert _pct(screen.loc["Regular Season", "value"]) == 33.9
    assert int(screen.loc["Regular Season", "games"]) == 11979

    # 1993-94 only: no playoff row at all (the screen shows a note in its place), and no error.
    only_1993 = share_of_shots_by_type(engine, 1993, 1993)
    assert "Playoffs" not in set(only_1993["season_type"])
    regular = _by_type(only_1993).loc["Regular Season"]
    assert not math.isnan(float(regular["value"])) and float(regular["value"]) > 0
