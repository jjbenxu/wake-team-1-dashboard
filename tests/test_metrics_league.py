"""Issue #12: league trends by season, section 1 (AC-1, AC-2, AC-3, AC-4, AC-20).

Each reconciliation test checks three things: the dashboard's function covers
the 37 seasons the spec names (1985-86 to 2022-23 without 2012-13), every
season's figure equals an independent query's, and the first and latest
seasons show the values written in the spec.

The independent query takes a different road from the dashboard: it splits
each game into two team rows (home and away) and adds up over those rows,
and it drops a season by asking "did it have any regular-season games?"
rather than naming 2012-13. Counting team rows keeps games with zero
three-point attempts in every total, and every rate is a season total
divided by a season total, never an average of game rates.
"""

import pytest

from conftest import scalar
from dashboard.metrics import (
    league_accuracy,
    league_attempts_per_game,
    league_share_of_points,
    league_share_of_shots,
    read_sql,
)

SEASONS = [year for year in range(1985, 2023) if year != 2012]  # 37 seasons

INDEPENDENT_BY_SEASON = """
WITH team_rows AS (
  SELECT RIGHT(season_id, 4)::int AS season, season_type,
         fg3a_home AS fg3a, fg3m_home AS fg3m, fga_home AS fga, pts_home AS pts
  FROM game
  UNION ALL
  SELECT RIGHT(season_id, 4)::int, season_type,
         fg3a_away, fg3m_away, fga_away, pts_away
  FROM game
)
SELECT season,
  1.0 * SUM(fg3a) / SUM(fga)     AS share_of_shots,
  1.0 * SUM(fg3a) / COUNT(*)     AS attempts_per_game,
  1.0 * SUM(fg3m) / SUM(fg3a)    AS accuracy,
  3.0 * SUM(fg3m) / SUM(pts)     AS share_of_points,
  COUNT(*) / 2                   AS games
FROM team_rows
WHERE season_type IN ('Regular Season', 'Playoffs')
  AND season BETWEEN 1985 AND 2022
GROUP BY season
HAVING SUM(CASE WHEN season_type = 'Regular Season' THEN 1 ELSE 0 END) > 0
ORDER BY season
"""


@pytest.fixture(scope="module")
def independent(engine):
    return read_sql(engine, INDEPENDENT_BY_SEASON).set_index("season")


def _check(on_screen, independent, column, first, latest, scale):
    """The 37 seasons, each equal to the independent figure, and the spec's two values."""
    assert list(on_screen["season"].astype(int)) == SEASONS
    screen = on_screen.set_index(on_screen["season"].astype(int))["value"]
    for season in SEASONS:
        assert round(float(screen[season]), 9) == round(
            float(independent.loc[season, column]), 9
        ), f"season {season}"
    assert round(float(screen[1985]) * scale, 1) == first
    assert round(float(screen[2022]) * scale, 1) == latest


def test_ac1_share_of_shots_reconciles(engine, independent):
    _check(league_share_of_shots(engine), independent, "share_of_shots", 3.8, 38.8, 100)


def test_ac2_attempts_per_game_reconciles(engine, independent):
    _check(league_attempts_per_game(engine), independent, "attempts_per_game", 3.4, 34.2, 1)


def test_ac3_accuracy_reconciles(engine, independent):
    _check(league_accuracy(engine), independent, "accuracy", 28.6, 36.0, 100)


def test_ac4_share_of_points_reconciles(engine, independent):
    _check(league_share_of_points(engine), independent, "share_of_points", 2.6, 32.3, 100)


def test_ac20_no_preseason_or_all_star(engine):
    # The data does hold the games that must be left out, so the check means something.
    def count(season_type):
        return scalar(
            engine,
            "SELECT COUNT(*) FROM game WHERE season_type = :t "
            "AND RIGHT(season_id, 4)::int BETWEEN 1985 AND 2022",
            {"t": season_type},
        )

    assert count("Pre Season") == 1536
    assert count("All Star") == 37

    # The dashboard counts every regular-season and playoff game, and nothing
    # else: the 44,909 games in scope less 2012-13's 85 playoff games.
    in_scope = scalar(
        engine,
        "SELECT COUNT(DISTINCT game_id) FROM game "
        "WHERE season_type IN ('Regular Season', 'Playoffs') "
        "AND RIGHT(season_id, 4)::int BETWEEN 1985 AND 2022 "
        "AND RIGHT(season_id, 4) <> '2012'",
    )
    on_screen = league_attempts_per_game(engine)
    assert int(on_screen["games"].sum()) == in_scope == 44909 - 85
