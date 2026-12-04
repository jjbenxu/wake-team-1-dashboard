"""The data layer: one function for each figure the dashboard shows.

Each function takes the database engine and returns a small DataFrame. The
heavy work (joining, filtering, adding up) happens in SQL on the server, so
only the finished numbers travel to the app. Queries on the course server
stop after 30 seconds; aggregating in SQL keeps them well under that.

The screens in streamlit_app.py call these functions; the tests in tests/
call the same functions and check their answers against the database.

Add one function here for each figure your spec defines.
"""

import pandas as pd
import sqlalchemy
from sqlalchemy import text


def read_sql(engine: sqlalchemy.Engine, sql: str, params: dict | None = None) -> pd.DataFrame:
    """Run one read-only query and hand back the rows.

    Values from filters go in `params` (written `:name` in the SQL), never
    pasted into the SQL text.
    """
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params)


def about(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """What this database is, in one row. Every course database has it."""
    return read_sql(engine, "SELECT display_name, description, granularity FROM meta.about")


def league_share_of_shots(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Three-point share of shots by season (spec: Three-point share of shots; AC-1).

    Games in scope only (regular season and playoffs, 1985-86 to 2022-23),
    both teams added. Three-point attempts / all field-goal attempts, from the
    season's totals. 2012-13 is left out entirely (its regular season is
    missing), so there are 37 rows.

    One row per season, oldest first, with columns: season (the year it
    started, 1985 for 1985-86), value (a share from 0 to 1, unrounded).
    """
    return _league_by_season(engine, "1.0 * fg3a / fga")


def league_attempts_per_game(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Three-point attempts per team per game by season (spec; AC-2).

    Games in scope only, both teams added: three-point attempts / (2 x games).
    Every game counts, including games where nobody tried a three. 2012-13 is
    left out entirely, so there are 37 rows.

    One row per season, oldest first, with columns: season, value (attempts
    per team per game, unrounded), games (games counted that season).
    """
    return _league_by_season(engine, "1.0 * fg3a / (2 * games)", ", games")


def league_accuracy(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Three-point accuracy by season (spec: Three-point accuracy; AC-3).

    Games in scope only, both teams added: three-pointers made / three-point
    attempts, from the season's totals (not an average of game rates).
    2012-13 is left out entirely, so there are 37 rows.

    One row per season, oldest first, with columns: season, value (a share
    from 0 to 1, unrounded).
    """
    return _league_by_season(engine, "1.0 * fg3m / fg3a")


def league_share_of_points(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Share of points from three-pointers by season (spec; AC-4).

    Games in scope only, both teams added: 3 x three-pointers made / points
    scored, from the season's totals. 2012-13 is left out entirely, so there
    are 37 rows.

    One row per season, oldest first, with columns: season, value (a share
    from 0 to 1, unrounded).
    """
    return _league_by_season(engine, "3.0 * fg3m / pts")


# Each season's league totals, both teams added, over the games in scope
# (regular season and playoffs, 1985-86 to 2022-23). A season with no
# regular-season games is left out entirely: that is 2012-13, whose regular
# season is missing from the data, so its playoffs alone would mislead.
_LEAGUE_SEASON_SQL = """
WITH season_totals AS (
  SELECT RIGHT(season_id, 4)::int AS season,
         SUM(fg3a_home + fg3a_away) AS fg3a,
         SUM(fg3m_home + fg3m_away) AS fg3m,
         SUM(fga_home + fga_away)   AS fga,
         SUM(pts_home + pts_away)   AS pts,
         COUNT(DISTINCT game_id)    AS games
  FROM game
  WHERE season_type IN ('Regular Season', 'Playoffs')
    AND RIGHT(season_id, 4)::int BETWEEN 1985 AND 2022
  GROUP BY RIGHT(season_id, 4)::int
  HAVING COUNT(*) FILTER (WHERE season_type = 'Regular Season') > 0
)
SELECT season, {value} AS value{extra_columns}
FROM season_totals
ORDER BY season
"""


def _league_by_season(engine: sqlalchemy.Engine, value: str, extra_columns: str = "") -> pd.DataFrame:
    """One league figure per season, oldest first.

    `value` is a fixed formula over the season totals (fg3a, fg3m, fga, pts,
    games); `extra_columns` adds season totals to the result as they are,
    written with a leading comma (", games"). Only these fixed strings from
    this file reach the SQL; nothing a viewer chooses does.
    """
    return read_sql(engine, _LEAGUE_SEASON_SQL.format(value=value, extra_columns=extra_columns))


def top_five_teams(engine: sqlalchemy.Engine, season: int, measure: str) -> pd.DataFrame:
    """The season's five teams ranked highest on one measure (spec: Top five teams).

    `season` is the year the season started (2022 for 2022-23); regular-season
    games only. `measure` is "accuracy" (team three-pointers made / attempts)
    or "attempts" (team three-point attempts / games played). Ties: on
    accuracy, more attempts ranks higher; on attempts per game, higher
    accuracy; then the lower team id. Ranks use unrounded values.

    One row per team, best first, with columns: rank (1-5), team_id,
    team_name (the name the team used that season), value (accuracy as a
    share from 0 to 1, or attempts per game), won, played.
    """
    return _ranked_teams(engine, season, measure, best_first=True)


def bottom_five_teams(engine: sqlalchemy.Engine, season: int, measure: str) -> pd.DataFrame:
    """The season's five teams ranked lowest on one measure (spec: Bottom five teams).

    The same ranking as `top_five_teams`, read from the other end: one row per
    team, lowest first, with the same columns; rank 1 is the lowest team.
    """
    return _ranked_teams(engine, season, measure, best_first=False)


# Each team's regular-season totals for one season: a game counts once for the
# home team and once for the away team.
_TEAM_SEASON_SQL = """
WITH games AS (
  SELECT * FROM game
  WHERE season_type = 'Regular Season' AND RIGHT(season_id, 4) = :season
), team_games AS (
  SELECT team_id_home AS team_id, team_name_home AS team_name,
         fg3m_home AS fg3m, fg3a_home AS fg3a, wl_home AS wl
  FROM games
  UNION ALL
  SELECT team_id_away, team_name_away, fg3m_away, fg3a_away, wl_away
  FROM games
), team_season AS (
  SELECT team_id, MAX(team_name) AS team_name,
         SUM(fg3m) AS fg3m, SUM(fg3a) AS fg3a, COUNT(*) AS played,
         SUM(CASE WHEN wl = 'W' THEN 1 ELSE 0 END) AS won
  FROM team_games
  GROUP BY team_id
)
SELECT team_id, team_name, {value} AS value, won, played
FROM (
  SELECT team_id, team_name, won, played, fg3a,
         1.0 * fg3m / fg3a AS accuracy,
         1.0 * fg3a / played AS attempts
  FROM team_season
) t
ORDER BY {order}
LIMIT 5
"""

# Best-first order for each measure, with the spec's tie rules. Only these
# fixed strings ever reach the SQL; the viewer's choices go in as parameters.
# Each key is also the name of the measure's column in the query.
_BEST_FIRST = {
    "accuracy": ["accuracy DESC", "fg3a DESC", "team_id ASC"],
    "attempts": ["attempts DESC", "accuracy DESC", "team_id ASC"],
}


def _flip(term: str) -> str:
    """Reverse one ORDER BY term, so the bottom five is the top-five order read backwards."""
    column, direction = term.split()
    return f"{column} {'ASC' if direction == 'DESC' else 'DESC'}"


def _ranked_teams(engine: sqlalchemy.Engine, season: int, measure: str, best_first: bool) -> pd.DataFrame:
    """Five teams from one end of the season's ranking on `measure` (unrounded values)."""
    if measure not in _BEST_FIRST:
        raise ValueError(f"measure must be one of {sorted(_BEST_FIRST)}, not {measure!r}")
    order = _BEST_FIRST[measure]
    if not best_first:
        order = [_flip(term) for term in order]
    sql = _TEAM_SEASON_SQL.format(value=measure, order=", ".join(order))
    df = read_sql(engine, sql, {"season": str(int(season))})
    df.insert(0, "rank", range(1, len(df) + 1))
    return df


# --- Issue #13: shorter-line comparison, margins and three-point gap bands -------


def shorter_line_periods(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Three-point share of shots before, during and after the shorter line
    (question 3; AC-5).

    Games in scope in nine seasons: before (1991-92 to 1993-94), during
    (1994-95 to 1996-97) and after (1997-98 to 1999-00). Three-point attempts
    / all field-goal attempts, pooled over every game in the period.

    One row per period, in time order, with columns: period ('before',
    'during', 'after'), first_season, last_season (years the seasons started),
    value (a share from 0 to 1, unrounded).
    """
    sql = "WITH " + _IN_SCOPE_CTE + """,
periods (period, first_season, last_season) AS (
  VALUES ('before', 1991, 1993), ('during', 1994, 1996), ('after', 1997, 1999)
)
SELECT p.period, p.first_season, p.last_season,
       1.0 * SUM(g.fg3a_home + g.fg3a_away) / SUM(g.fga_home + g.fga_away) AS value
FROM periods p
JOIN in_scope g ON g.season BETWEEN p.first_season AND p.last_season
GROUP BY p.period, p.first_season, p.last_season
ORDER BY p.first_season
"""
    return read_sql(engine, sql)


# The two margin figures and the games behind them, shared by the by-season and
# gap-band versions. A lopsided game is one won by 20 points or more.
_MARGIN_COLUMNS = """
       AVG(ABS(pts_home - pts_away))::float AS average_margin,
       1.0 * COUNT(*) FILTER (WHERE ABS(pts_home - pts_away) >= 20) / COUNT(*) AS lopsided_share,
       COUNT(*) AS games"""


def margins_by_season(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Average winning margin and share of games won by 20 or more, by season
    (question 7; AC-12).

    Games in scope (regular season and playoffs). 2012-13 is left out entirely
    (its regular season is missing), so there are 37 rows.

    One row per season, oldest first, with columns: season (the year it
    started), average_margin (points, unrounded), lopsided_share (0 to 1,
    unrounded), games.
    """
    sql = _SEASONS_CTE + f"""
SELECT season, {_MARGIN_COLUMNS}
FROM seasons
GROUP BY season
ORDER BY season
"""
    return read_sql(engine, sql)


def margins_by_three_point_gap(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Winning margin and 20-point games by the difference in three-pointers
    made (question 8; AC-13).

    All games in scope pooled, including the 2012-13 playoffs.

    One row per band, smallest gap first, with columns: band ('0 to 2',
    '3 to 5', '6 or more'), average_margin (points, unrounded), lopsided_share
    (0 to 1, unrounded), games.
    """
    sql = "WITH " + _IN_SCOPE_CTE + f""",
banded AS (
  SELECT CASE WHEN ABS(fg3m_home - fg3m_away) <= 2 THEN '0 to 2'
              WHEN ABS(fg3m_home - fg3m_away) <= 5 THEN '3 to 5'
              ELSE '6 or more' END AS band,
         ABS(fg3m_home - fg3m_away) AS gap, pts_home, pts_away
  FROM in_scope
)
SELECT band, {_MARGIN_COLUMNS}
FROM banded
GROUP BY band
ORDER BY MIN(gap)
"""
    return read_sql(engine, sql)


# --- Issue #16: the team with more threes, and playoffs against regular season ---
#
# The range figures take the first and last season of the range, each written
# as the year the season started (2013 for 2013-14), and return one row per
# game type, season_type 'Playoffs' or 'Regular Season'. A game type with no
# games in the range (the playoffs of 1993-94, for example) has no row at all,
# never a zero, so the screen can show a note in its place. Every rate is a
# total divided by a total, never an average of game-by-game rates.

# The games in scope (regular season and playoffs, 1985-86 to 2022-23), one
# row per game, with the season as the year it started.
_IN_SCOPE_CTE = """
in_scope AS (
  SELECT RIGHT(season_id, 4)::int AS season, *
  FROM game
  WHERE season_type IN ('Regular Season', 'Playoffs')
    AND RIGHT(season_id, 4)::int BETWEEN 1985 AND 2022
)
"""

# The same games, less any season with no regular-season games (2012-13, whose
# regular season is missing, so its playoffs alone would mislead).
_SEASONS_CTE = "WITH " + _IN_SCOPE_CTE + """,
seasons AS (
  SELECT * FROM in_scope
  WHERE season IN (SELECT season FROM in_scope
                   GROUP BY season
                   HAVING COUNT(*) FILTER (WHERE season_type = 'Regular Season') > 0)
)
"""

# The "team that made more threes" figure, shared by the by-season and range
# versions: of the games where the two teams made different numbers of
# three-pointers, the share won by the team that made more.
_THREES_DIFFER = "fg3m_home <> fg3m_away"
_MORE_THREES_WON = (
    "((fg3m_home > fg3m_away AND wl_home = 'W') OR (fg3m_away > fg3m_home AND wl_away = 'W'))"
)
_MORE_THREES_WIN_SHARE = f"1.0 * COUNT(*) FILTER (WHERE {_MORE_THREES_WON}) / COUNT(*)"


def more_threes_win_share(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Win share of the team that made more three-pointers, by season (question 6; AC-11).

    Games in scope (regular season and playoffs, 1985-86 to 2022-23) where the
    two teams made different numbers of three-pointers; games where both made
    the same number are left out. Wins by the team that made more / those
    games. 2012-13 is left out entirely (its regular season is missing), so
    there are 37 rows.

    One row per season, oldest first, with columns: season (the year it
    started), value (a share from 0 to 1, unrounded), games (games counted).
    """
    sql = _SEASONS_CTE + f"""
SELECT season,
       {_MORE_THREES_WIN_SHARE} AS value,
       COUNT(*) AS games
FROM seasons
WHERE {_THREES_DIFFER}
GROUP BY season
ORDER BY season
"""
    return read_sql(engine, sql)


def playoffs_vs_regular_by_season(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Three-point share of shots and accuracy, playoffs beside regular season, by season (question 9; AC-14).

    Each game type's own season totals: three-point attempts / all field-goal
    attempts, and three-pointers made / three-point attempts. 2012-13 is left
    out entirely, so there are 37 rows. The five seasons whose playoff games
    are missing (1993-94, 1995-96, 1999-00, 2001-02, 2005-06) keep their row
    with the playoff columns empty (no value, never a zero), so 32 seasons
    show both.

    One row per season, oldest first, with columns: season,
    regular_share_of_shots, regular_accuracy, playoff_share_of_shots,
    playoff_accuracy (shares from 0 to 1, unrounded).
    """
    # A season with no playoff games sums to NULL, so its playoff columns come back empty.
    columns = []
    for prefix, season_type in (("regular", "Regular Season"), ("playoff", "Playoffs")):
        only = f"FILTER (WHERE season_type = '{season_type}')"
        columns += [
            f"1.0 * SUM(fg3a_home + fg3a_away) {only} / SUM(fga_home + fga_away) {only} AS {prefix}_share_of_shots",
            f"1.0 * SUM(fg3m_home + fg3m_away) {only} / SUM(fg3a_home + fg3a_away) {only} AS {prefix}_accuracy",
        ]
    sql = _SEASONS_CTE + f"""
SELECT season, {", ".join(columns)}
FROM seasons
GROUP BY season
ORDER BY season
"""
    return read_sql(engine, sql)


def more_threes_win_share_by_type(
    engine: sqlalchemy.Engine, first_season: int, last_season: int
) -> pd.DataFrame:
    """Win share of the team that made more three-pointers over a season range, by game type (question 10; AC-15).

    Games in the range where the two teams made different numbers of
    three-pointers; every game in scope counts (2012-13's playoffs included
    when the range covers it).

    One row per game type with games in the range, columns: season_type,
    value (a share from 0 to 1, unrounded), games (games counted).
    """
    return _range_by_type(
        engine, first_season, last_season,
        value=_MORE_THREES_WIN_SHARE,
        games_counted=_THREES_DIFFER,
    )


# One figure per game type over a season range. Every game in scope counts,
# 2012-13's playoffs included; a game type with no games in the range has no row.
_RANGE_BY_TYPE_SQL = "WITH " + _IN_SCOPE_CTE + """
SELECT season_type, {value} AS value, COUNT(*) AS games
FROM in_scope
WHERE season BETWEEN :first_season AND :last_season
  AND {games_counted}
GROUP BY season_type
ORDER BY season_type
"""


def _range_by_type(
    engine: sqlalchemy.Engine, first_season: int, last_season: int, value: str, games_counted: str = "TRUE"
) -> pd.DataFrame:
    """One figure per game type over the range. `value` is a fixed formula over
    the games counted, and `games_counted` a fixed condition on which games
    count; only these strings from this file reach the SQL, and the seasons go
    in as parameters."""
    sql = _RANGE_BY_TYPE_SQL.format(value=value, games_counted=games_counted)
    return read_sql(engine, sql, {"first_season": int(first_season), "last_season": int(last_season)})


def lopsided_share_by_type(
    engine: sqlalchemy.Engine, first_season: int, last_season: int
) -> pd.DataFrame:
    """Share of games won by 20 points or more over a season range, by game type (question 11; AC-16).

    Games won by 20 or more / all games in the range; every game in scope
    counts.

    One row per game type with games in the range, columns: season_type,
    value (a share from 0 to 1, unrounded), games (games counted).
    """
    return _range_by_type(
        engine, first_season, last_season,
        value="1.0 * COUNT(*) FILTER (WHERE ABS(pts_home - pts_away) >= 20) / COUNT(*)",
    )


def share_of_shots_by_type(
    engine: sqlalchemy.Engine, first_season: int, last_season: int
) -> pd.DataFrame:
    """Three-point share of shots pooled over a season range, by game type (question 15; AC-28).

    Every game's three-point attempts and field-goal attempts in the range are
    added first, then divided once (not an average of season shares).

    One row per game type with games in the range, columns: season_type,
    value (a share from 0 to 1, unrounded), games (games counted).
    """
    return _range_by_type(
        engine, first_season, last_season,
        value="1.0 * SUM(fg3a_home + fg3a_away) / SUM(fga_home + fga_away)",
    )


# --- Issue #15: win shares and lopsided wins by group --------------------------
#
# Every season is ranked in one query, with the same measures and tie rules as
# `top_five_teams`. "all other teams" (team_group 'rest') is every team outside
# the top five, so it includes the bottom five. The group names are 'top',
# 'rest' and 'bottom'; the measures are 'accuracy' and 'attempts'.


def _grouped_teams_sql(groups: str, part: str, whole: str) -> str:
    """The query for one figure by season, measure and group.

    The figure is the group's total `part` over its total `whole`; `groups` is
    the list of group names wanted. Only fixed strings from this file are
    passed in.
    """
    ranks = ",\n".join(
        f"         ROW_NUMBER() OVER (PARTITION BY season ORDER BY {', '.join(order)}) AS {measure}_rank"
        for measure, order in _BEST_FIRST.items()
    )
    return "WITH " + _IN_SCOPE_CTE + f""", games AS (
  SELECT *, ABS(pts_home - pts_away) >= 20 AS lopsided
  FROM in_scope
  WHERE season_type = 'Regular Season'
), team_games AS (
  SELECT season, team_id_home AS team_id, fg3m_home AS fg3m, fg3a_home AS fg3a,
         wl_home AS wl, lopsided
  FROM games
  UNION ALL
  SELECT season, team_id_away, fg3m_away, fg3a_away, wl_away, lopsided
  FROM games
), team_season AS (
  SELECT season, team_id, SUM(fg3a) AS fg3a, COUNT(*) AS played,
         COUNT(*) FILTER (WHERE wl = 'W') AS won,
         COUNT(*) FILTER (WHERE wl = 'W' AND lopsided) AS lopsided_wins,
         1.0 * SUM(fg3m) / SUM(fg3a) AS accuracy,
         1.0 * SUM(fg3a) / COUNT(*) AS attempts
  FROM team_games
  GROUP BY season, team_id
), ranked AS (
  SELECT *,
{ranks},
         COUNT(*) OVER (PARTITION BY season) AS teams
  FROM team_season
), grouped AS (
  SELECT r.season, m.measure, g.team_group, r.won, r.played, r.lopsided_wins
  FROM ranked r
  CROSS JOIN LATERAL (VALUES ('accuracy', r.accuracy_rank),
                             ('attempts', r.attempts_rank)) AS m(measure, place)
  CROSS JOIN LATERAL (VALUES ('top', m.place <= 5),
                             ('rest', m.place > 5),
                             ('bottom', m.place > r.teams - 5)) AS g(team_group, member)
  WHERE g.member AND g.team_group IN ({groups})
)
SELECT season, measure, team_group,
       1.0 * SUM({part}) / SUM({whole}) AS value,
       SUM({part})::int AS {part},
       SUM({whole})::int AS {whole}
FROM grouped
GROUP BY season, measure, team_group
ORDER BY measure, team_group, season
"""


def win_share_by_group(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Win share of the top five, all other teams and the bottom five, by season
    (questions 4, 5 and 12; AC-6, AC-7, AC-22).

    Regular season only: the group's games won / games played, pooled over its
    teams. 2012-13 has no regular season, so there are 37 seasons.

    One row per season, measure and group (37 x 2 x 3), oldest season first
    within each, with columns: season (the year it started), measure,
    team_group, value (a share from 0 to 1, unrounded), won, played.
    """
    return read_sql(engine, _grouped_teams_sql("'top', 'rest', 'bottom'", "won", "played"))


def lopsided_wins_by_group(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """Share of wins that were by 20 points or more, top five against all other
    teams, by season (question 13; AC-23).

    Regular season only: the group's wins by 20 or more / all of its wins.

    One row per season, measure and group ('top' and 'rest'), oldest season
    first within each, with columns: season, measure, team_group, value (a
    share from 0 to 1, unrounded), lopsided_wins, wins.
    """
    sql = _grouped_teams_sql("'top', 'rest'", "lopsided_wins", "won")
    return read_sql(engine, sql).rename(columns={"won": "wins"})


# --- Issue #31: the evidence lean (question 16; AC-29, AC-30) -------------------
#
# Four fixed comparisons, one per brief question, each pointing toward moving
# the line back or toward leaving it (spec: Metric definitions > Evidence lean).
# The directions are 'moving' and 'leaving'; the lean is 'moving', 'leaving' or
# 'none' (no clear lean).

_LEAN_FIRST, _LEAN_EARLIER, _LEAN_NOW = 1985, 2017, 2022   # 1985-86, 2017-18, 2022-23
_LEAN_RANGE = (2013, 2022)                                  # question D: 2013-14 to 2022-23


def evidence_comparisons(engine: sqlalchemy.Engine) -> pd.DataFrame:
    """The figures behind the four evidence-lean comparisons (question 16; AC-29).

    Fixed points, like the bottom-line figures; no filter reaches them.

    One row per comparison part, in this order, with columns: question ('A' to
    'D'), part (1 or 2), value and against (shares from 0 to 1, unrounded),
    rule ('higher': the part holds when value is higher than against; 'lower':
    when value is lower than against), games (the games behind `against` for
    question A, the 2017-18 season; empty for the other rows).

      A 1  share of shots, 2022-23              against 2017-18 (all games)   higher
      B 1  win share, top five by accuracy      against all other teams       higher
      B 2  win share, bottom five by accuracy   against one half (0.5)        lower
      C 1  share of games won by 20+, 2022-23   against 1985-86               higher
      C 2  share won by 20+, gap of 6 or more   against a gap of 0 to 2       higher
      D 1  playoff share of shots               against the regular season    higher
      D 2  playoff win share, team with more 3s against the regular season    higher

    B is 2022-23, regular season only; D is 2013-14 to 2022-23.
    """
    shots = league_share_of_shots(engine).set_index("season")["value"]
    by_season = margins_by_season(engine).set_index("season")
    bands = margins_by_three_point_gap(engine).set_index("band")["lopsided_share"]
    groups = win_share_by_group(engine)
    by_accuracy = groups[(groups["measure"] == "accuracy") & (groups["season"] == _LEAN_NOW)]
    win_share = by_accuracy.set_index("team_group")["value"]
    range_shots = share_of_shots_by_type(engine, *_LEAN_RANGE).set_index("season_type")["value"]
    more_threes = more_threes_win_share_by_type(engine, *_LEAN_RANGE).set_index("season_type")["value"]
    lopsided = by_season["lopsided_share"]

    rows = [
        ("A", 1, shots[_LEAN_NOW], shots[_LEAN_EARLIER], "higher", by_season.loc[_LEAN_EARLIER, "games"]),
        ("B", 1, win_share["top"], win_share["rest"], "higher", None),
        ("B", 2, win_share["bottom"], 0.5, "lower", None),
        ("C", 1, lopsided[_LEAN_NOW], lopsided[_LEAN_FIRST], "higher", None),
        ("C", 2, bands["6 or more"], bands["0 to 2"], "higher", None),
        ("D", 1, range_shots["Playoffs"], range_shots["Regular Season"], "higher", None),
        ("D", 2, more_threes["Playoffs"], more_threes["Regular Season"], "higher", None),
    ]
    frame = pd.DataFrame(rows, columns=["question", "part", "value", "against", "rule", "games"])
    return frame.astype({"value": float, "against": float, "games": float})


def comparison_directions(comparisons: pd.DataFrame) -> dict[str, str]:
    """Which way each comparison points: {'A': 'moving' or 'leaving', ...}.

    `comparisons` has the columns of `evidence_comparisons`. A question points
    toward moving the line back only when every one of its parts holds; a tie
    (value equal to against) does not hold, so it counts toward leaving it.
    """
    holds = {}
    for row in comparisons.itertuples():
        # Compared as the screen writes them (one decimal place), so two figures
        # that read the same on screen are a tie.
        value, against = round(float(row.value) * 100, 1), round(float(row.against) * 100, 1)
        part_holds = value > against if row.rule == "higher" else value < against
        holds[row.question] = holds.get(row.question, True) and part_holds
    return {question: "moving" if held else "leaving" for question, held in holds.items()}


def evidence_lean(directions: dict[str, str]) -> str:
    """The lean from the four directions (spec: Evidence lean).

    'moving' when 3 or 4 of the four point toward moving the line back,
    'leaving' when 3 or 4 point toward leaving it, 'none' at 2 and 2.
    """
    moving = sum(1 for way in directions.values() if way == "moving")
    leaving = len(directions) - moving
    if moving >= 3:
        return "moving"
    if leaving >= 3:
        return "leaving"
    return "none"
