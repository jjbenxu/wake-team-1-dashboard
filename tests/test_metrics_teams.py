"""Issue #14: each season's top five and bottom five teams, by three-point
accuracy and by three-point attempts per game (AC-8, AC-9, AC-27).

Each test checks two things for every row: the dashboard's function gives
the same teams, in the same order, with the same figures as an independent
query, and those figures are the ones the spec's criterion names.

The independent query takes a different road from the dashboard: it lists
the season's teams first, then goes through every game asking "was this team
home or away?", instead of stacking home rows and away rows.
"""

import pytest

from dashboard.metrics import bottom_five_teams, read_sql, top_five_teams

# Every team in one regular season, ranked best first on both measures,
# using the spec's tie rules and unrounded values.
INDEPENDENT_RANKING = """
WITH g AS (
  SELECT * FROM game
  WHERE season_type = 'Regular Season' AND RIGHT(season_id, 4) = :season
), teams AS (
  SELECT DISTINCT team_id_home AS team_id FROM g
), per_team AS (
  SELECT teams.team_id,
    SUM(CASE WHEN g.team_id_home = teams.team_id THEN g.fg3m_home ELSE g.fg3m_away END) AS fg3m,
    SUM(CASE WHEN g.team_id_home = teams.team_id THEN g.fg3a_home ELSE g.fg3a_away END) AS fg3a,
    COUNT(*) AS played,
    SUM(CASE WHEN (g.team_id_home = teams.team_id AND g.wl_home = 'W')
              OR (g.team_id_away = teams.team_id AND g.wl_away = 'W')
             THEN 1 ELSE 0 END) AS won,
    MAX(CASE WHEN g.team_id_home = teams.team_id THEN g.team_name_home
             ELSE g.team_name_away END) AS team_name
  FROM teams JOIN g ON teams.team_id IN (g.team_id_home, g.team_id_away)
  GROUP BY teams.team_id
)
SELECT team_id, team_name, won, played,
  1.0 * fg3m / fg3a AS accuracy,
  1.0 * fg3a / played AS attempts,
  RANK() OVER (ORDER BY 1.0 * fg3m / fg3a DESC, fg3a DESC, team_id) AS accuracy_rank,
  RANK() OVER (ORDER BY 1.0 * fg3a / played DESC, 1.0 * fg3m / fg3a DESC, team_id) AS attempts_rank
FROM per_team
"""


def independent_ranking(engine, season: int, measure: str):
    """All the season's teams, best first, as (team_id, name, value, won, played)."""
    df = read_sql(engine, INDEPENDENT_RANKING, {"season": str(season)})
    df = df.sort_values(f"{measure}_rank")
    return [
        (int(r.team_id), r.team_name, float(getattr(r, measure)), int(r.won), int(r.played))
        for r in df.itertuples()
    ]


def as_shown(measure: str, value: float) -> float:
    """The figure as the spec writes it: accuracy in percent, both to one decimal."""
    return round(value * 100, 1) if measure == "accuracy" else round(value, 1)


def check_list(on_screen, independent, expected, measure):
    """The screen's five rows equal the independent rows and the spec's values."""
    assert list(on_screen["rank"]) == [1, 2, 3, 4, 5]
    rows = list(
        zip(on_screen["team_id"], on_screen["team_name"], on_screen["value"],
            on_screen["won"], on_screen["played"])
    )
    assert len(rows) == 5
    for (tid, name, value, won, played), (i_tid, i_name, i_value, i_won, i_played) in zip(
        rows, independent
    ):
        assert (int(tid), name, int(won), int(played)) == (i_tid, i_name, i_won, i_played)
        assert float(value) == pytest.approx(i_value, rel=1e-9)
    assert [(n, as_shown(measure, float(v)), int(w), int(p)) for _, n, v, w, p in rows] == expected


# AC-8: 2022-23, top five, best first: (team, figure, games won, games played)
AC8_TOP_2022 = {
    "accuracy": [
        ("Philadelphia 76ers", 38.7, 54, 82),
        ("Golden State Warriors", 38.5, 44, 82),
        ("LA Clippers", 38.1, 44, 82),
        ("Denver Nuggets", 37.9, 53, 82),
        ("Brooklyn Nets", 37.8, 45, 82),
    ],
    "attempts": [
        ("Golden State Warriors", 43.2, 44, 82),
        ("Boston Celtics", 42.6, 57, 82),
        ("Dallas Mavericks", 41.0, 38, 82),
        ("Milwaukee Bucks", 40.3, 58, 82),
        ("Utah Jazz", 37.8, 37, 82),
    ],
}

# AC-27: 2022-23, bottom five, lowest first
AC27_BOTTOM_2022 = {
    "accuracy": [
        ("Houston Rockets", 32.7, 22, 82),
        ("Charlotte Hornets", 33.0, 27, 82),
        ("Toronto Raptors", 33.5, 41, 82),
        ("Miami Heat", 34.4, 44, 82),
        ("San Antonio Spurs", 34.5, 22, 82),
    ],
    "attempts": [
        ("Chicago Bulls", 28.9, 40, 82),
        ("New Orleans Pelicans", 30.1, 42, 82),
        ("Atlanta Hawks", 30.5, 41, 82),
        ("Orlando Magic", 31.1, 34, 82),
        ("Los Angeles Lakers", 31.2, 43, 82),
    ],
}

# AC-9: 2015-16, Golden State leads both lists
AC9_LEADER_2015 = {
    "accuracy": ("Golden State Warriors", 41.6, 73, 82),
    "attempts": ("Golden State Warriors", 31.6, 73, 82),
}


@pytest.mark.parametrize("measure", ["accuracy", "attempts"])
def test_ac8_top_five_2022_reconciles(engine, measure):
    on_screen = top_five_teams(engine, 2022, measure)
    independent = independent_ranking(engine, 2022, measure)[:5]
    check_list(on_screen, independent, AC8_TOP_2022[measure], measure)


@pytest.mark.parametrize("measure", ["accuracy", "attempts"])
def test_ac9_top_five_2015_reconciles(engine, measure):
    on_screen = top_five_teams(engine, 2015, measure)
    independent = independent_ranking(engine, 2015, measure)[:5]
    expected = [(n, as_shown(measure, v), w, p) for _, n, v, w, p in independent]
    assert expected[0] == AC9_LEADER_2015[measure]
    check_list(on_screen, independent, expected, measure)


@pytest.mark.parametrize("measure", ["accuracy", "attempts"])
def test_ac27_bottom_five_2022_reconciles(engine, measure):
    on_screen = bottom_five_teams(engine, 2022, measure)
    independent = independent_ranking(engine, 2022, measure)[::-1][:5]
    check_list(on_screen, independent, AC27_BOTTOM_2022[measure], measure)
