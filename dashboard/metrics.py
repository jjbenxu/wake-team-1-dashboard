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
    raise NotImplementedError("Issue #14")


def bottom_five_teams(engine: sqlalchemy.Engine, season: int, measure: str) -> pd.DataFrame:
    """The season's five teams ranked lowest on one measure (spec: Bottom five teams).

    The same ranking as `top_five_teams`, read from the other end: one row per
    team, lowest first, with the same columns; rank 1 is the lowest team.
    """
    raise NotImplementedError("Issue #14")
