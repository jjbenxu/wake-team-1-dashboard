"""Season helpers shared by every page with season-by-season charts."""

import pandas as pd

MISSING_SEASON = 2012  # 2012-13: no regular season in the data

# The shorter line (1994-95 to 1996-97) is shaded on every trend chart; x is the
# season's start year, so the band covers 1994 through 1996.
LINE_MOVED_IN = (1993.5, 1996.5, "League moved the line in, 1994-95 to 1996-97")


def season_label(start: int) -> str:
    """2022 -> '2022-23'."""
    return f"{start}-{(start + 1) % 100:02d}"


def with_empty_2012(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Add an empty 2012-13 point to every line, so the chart shows a gap, not a zero."""
    gaps = df[keys].drop_duplicates().assign(season=MISSING_SEASON, value=float("nan"))
    return pd.concat([df, gaps], ignore_index=True)


# Pass to charts.trend_line / charts.compare_lines: gap, "2022-23" labels, shaded band.
SEASON_AXIS = {"missing": [MISSING_SEASON], "tick_label": season_label, "shade": LINE_MOVED_IN}
