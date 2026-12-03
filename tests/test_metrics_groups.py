"""Issue #15: win shares by group (top five, all other teams, bottom five) and
the share of each group's wins that were by 20 points or more
(AC-6, AC-7, AC-22, AC-23).

Each test checks two things: for every season, the dashboard's figures equal
those built from an independent query, and the seasons the spec names show
the spec's values.

The independent query takes a different road from the dashboard: it returns
every team's season totals and ranks (listing the teams first, then asking of
each game "was this team home or away?"), and the groups are added up here.
"""

import pytest

from dashboard.metrics import lopsided_wins_by_group, read_sql, win_share_by_group

INDEPENDENT_TEAM_SEASONS = """
WITH g AS (
  SELECT RIGHT(season_id, 4)::int AS season, * FROM game
  WHERE season_type = 'Regular Season'
    AND RIGHT(season_id, 4)::int BETWEEN 1985 AND 2022
), teams AS (
  SELECT DISTINCT season, team_id_home AS team_id FROM g
), per_team AS (
  SELECT teams.season, teams.team_id,
    SUM(CASE WHEN g.team_id_home = teams.team_id THEN g.fg3m_home ELSE g.fg3m_away END) AS fg3m,
    SUM(CASE WHEN g.team_id_home = teams.team_id THEN g.fg3a_home ELSE g.fg3a_away END) AS fg3a,
    COUNT(*) AS played,
    COUNT(*) FILTER (WHERE (g.team_id_home = teams.team_id AND g.wl_home = 'W')
                        OR (g.team_id_away = teams.team_id AND g.wl_away = 'W')) AS won,
    COUNT(*) FILTER (WHERE ((g.team_id_home = teams.team_id AND g.wl_home = 'W')
                         OR (g.team_id_away = teams.team_id AND g.wl_away = 'W'))
                       AND ABS(g.pts_home - g.pts_away) >= 20) AS big_wins
  FROM teams
  JOIN g ON g.season = teams.season AND teams.team_id IN (g.team_id_home, g.team_id_away)
  GROUP BY teams.season, teams.team_id
)
SELECT season, team_id, won, played, big_wins,
  RANK() OVER (PARTITION BY season
               ORDER BY 1.0 * fg3m / fg3a DESC, fg3a DESC, team_id) AS accuracy_rank,
  RANK() OVER (PARTITION BY season
               ORDER BY 1.0 * fg3a / played DESC, 1.0 * fg3m / fg3a DESC, team_id) AS attempts_rank,
  COUNT(*) OVER (PARTITION BY season) AS teams
FROM per_team
"""


@pytest.fixture(scope="module")
def team_seasons(engine):
    return read_sql(engine, INDEPENDENT_TEAM_SEASONS)


@pytest.fixture(scope="module")
def win_shares(engine):
    return win_share_by_group(engine)


@pytest.fixture(scope="module")
def lopsided(engine):
    return lopsided_wins_by_group(engine)


def independent_groups(team_seasons, measure, group, top, bottom):
    """Per season, the group's totals of `top` and `bottom`: {season: (a, b)}."""
    rank = team_seasons[f"{measure}_rank"]
    members = {
        "top": rank <= 5,
        "rest": rank > 5,
        "bottom": rank > team_seasons["teams"] - 5,
    }[group]
    sums = team_seasons[members].groupby("season")[[top, bottom]].sum()
    return {int(s): (int(r[top]), int(r[bottom])) for s, r in sums.iterrows()}


def check_series(figures, team_seasons, measure, group, columns, independent_columns):
    """Every season of one line on screen equals the independent totals."""
    line = figures[(figures["measure"] == measure) & (figures["team_group"] == group)]
    seasons = list(line["season"])
    assert seasons == sorted(seasons)
    assert len(seasons) == 37 and 2012 not in seasons
    expected = independent_groups(team_seasons, measure, group, *independent_columns)
    assert seasons == sorted(expected)
    for _, row in line.iterrows():
        part, whole = expected[int(row["season"])]
        assert (int(row[columns[0]]), int(row[columns[1]])) == (part, whole)
        assert float(row["value"]) == pytest.approx(part / whole, rel=1e-9)
    return line.set_index("season")


def percent(line, season):
    return round(float(line.loc[season, "value"]) * 100, 1)


def check_win_share(win_shares, team_seasons, measure, group, in_2022, in_2015):
    line = check_series(win_shares, team_seasons, measure, group,
                        ("won", "played"), ("won", "played"))
    assert (percent(line, 2022), percent(line, 2015)) == (in_2022, in_2015)


def test_ac6_win_share_by_accuracy_reconciles(win_shares, team_seasons):
    check_win_share(win_shares, team_seasons, "accuracy", "top", 58.5, 68.8)
    check_win_share(win_shares, team_seasons, "accuracy", "rest", 48.3, 46.2)


def test_ac7_win_share_by_attempts_reconciles(win_shares, team_seasons):
    check_win_share(win_shares, team_seasons, "attempts", "top", 57.1, 63.7)
    check_win_share(win_shares, team_seasons, "attempts", "rest", 48.6, 47.3)


def test_ac22_bottom_five_win_share_reconciles(win_shares, team_seasons):
    check_win_share(win_shares, team_seasons, "accuracy", "bottom", 38.0, 45.9)
    check_win_share(win_shares, team_seasons, "attempts", "bottom", 48.8, 48.3)


def test_ac23_lopsided_wins_by_group_reconcile(lopsided, team_seasons):
    assert set(lopsided["team_group"]) == {"top", "rest"}
    shown = {
        ("accuracy", "top"): (16.7, 17.0),
        ("accuracy", "rest"): (15.4, 13.4),
        ("attempts", "top"): (17.1, 18.0),
        ("attempts", "rest"): (15.3, 13.2),
    }
    for (measure, group), values in shown.items():
        line = check_series(lopsided, team_seasons, measure, group,
                            ("lopsided_wins", "wins"), ("big_wins", "won"))
        assert (percent(line, 2022), percent(line, 2015)) == values
        if (measure, group) == ("accuracy", "top"):
            assert (int(line.loc[2022, "lopsided_wins"]), int(line.loc[2022, "wins"])) == (40, 240)
