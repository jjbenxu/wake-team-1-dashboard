"""4. Whether the playoffs differ: drawn in design.md (Issue #22).

Headline, three number tiles and four charts, at the default season range
(2013-14 to 2022-23). The range filter is a later task, so the range is fixed here.
"""

import pandas as pd
import streamlit as st

from dashboard import charts, db, metrics
from dashboard.seasons import MISSING_SEASON, SEASON_AXIS, season_label, with_empty_2012

FIRST_SEASON, LAST_SEASON = 2013, 2022   # 2013-14 to 2022-23, the default range
PLAYOFFS, REGULAR = "Playoffs", "Regular season"
# Seasons whose playoff games are missing from the data (AC-31), as the spec names them.
# 2012-13 (no regular season) is marked separately, with MISSING_SEASON.
NO_PLAYOFF_SEASONS = [1993, 1995, 1999, 2001, 2005]
MISSING_NOTE = (
    "Missing from the data: the playoff games of "
    + ", ".join(season_label(s) for s in NO_PLAYOFF_SEASONS)
    + f", and the {season_label(MISSING_SEASON)} regular season."
)


# Cached for ten minutes: every viewer shares one answer.
@st.cache_data(ttl=600)
def load_by_season() -> pd.DataFrame:
    return metrics.playoffs_vs_regular_by_season(db.get_engine())


@st.cache_data(ttl=600)
def load_share_of_shots() -> pd.DataFrame:
    return metrics.share_of_shots_by_type(db.get_engine(), FIRST_SEASON, LAST_SEASON)


@st.cache_data(ttl=600)
def load_more_threes() -> pd.DataFrame:
    return metrics.more_threes_win_share_by_type(db.get_engine(), FIRST_SEASON, LAST_SEASON)


@st.cache_data(ttl=600)
def load_lopsided() -> pd.DataFrame:
    return metrics.lopsided_share_by_type(db.get_engine(), FIRST_SEASON, LAST_SEASON)


def by_game_type(df: pd.DataFrame) -> pd.DataFrame:
    """The range figure, one row per game type, indexed by 'Playoffs' / 'Regular season'."""
    return df.assign(season_type=df["season_type"].map({"Playoffs": PLAYOFFS, "Regular Season": REGULAR})
                     ).set_index("season_type")


def season_lines(by_season: pd.DataFrame, measure: str) -> pd.DataFrame:
    """One long table for compare_lines: season, line (playoffs / regular), value.

    Seasons with no playoff games keep a playoff row with no value, and 2012-13
    gets an empty point on both lines, so the chart shows gaps, never zeros.
    """
    parts = [
        pd.DataFrame({"season": by_season["season"], "line": name, "value": by_season[f"{prefix}_{measure}"]})
        for name, prefix in ((PLAYOFFS, "playoff"), (REGULAR, "regular"))
    ]
    data = with_empty_2012(pd.concat(parts, ignore_index=True), ["line"])
    data["order"] = data["line"].map({PLAYOFFS: 0, REGULAR: 1})
    return data.sort_values(["season", "order"], kind="stable")


def game_type_bars(df: pd.DataFrame) -> pd.DataFrame:
    """Bars for a ranked_bar: each label carries its game count."""
    return pd.DataFrame({
        "label": [f"{name} ({int(df.loc[name, 'games']):,} games)" for name in (PLAYOFFS, REGULAR)],
        "value": [df.loc[name, "value"] for name in (PLAYOFFS, REGULAR)],
    })


by_season = load_by_season()
shots = by_game_type(load_share_of_shots())
more_threes = by_game_type(load_more_threes())
lopsided = by_game_type(load_lopsided())

# Every playoff figure below needs playoff games in the range; the default range has them.
shots_p, shots_r = shots.loc[PLAYOFFS, "value"], shots.loc[REGULAR, "value"]
more_p, more_r = more_threes.loc[PLAYOFFS, "value"], more_threes.loc[REGULAR, "value"]
lop_p, lop_r = lopsided.loc[PLAYOFFS, "value"], lopsided.loc[REGULAR, "value"]
range_label = f"{season_label(FIRST_SEASON)} to {season_label(LAST_SEASON)}"

st.title("4. Whether the playoffs differ")
charts.headline(
    f"Over {range_label} the team with more threes won {charts.fmt(more_p, 'percent')} of playoff games "
    f"and {charts.fmt(more_r, 'percent')} of regular-season games.",
    f"Playoff games compared with regular-season games, {range_label} (tiles and bar charts). "
    "Share of shots = three-point attempts / all field-goal attempts; accuracy = threes made / "
    "three-point attempts; lopsided = won by 20 or more points. The win share of the team with more "
    "threes leaves out games where both teams made the same number. The two season-by-season charts "
    "show every season and ignore the range.",
)

charts.kpi_row(
    [
        {"label": "Playoff three-point share", "value": shots_p, "kind": "percent",
         "delta": shots_p - shots_r, "versus": f"vs {charts.fmt(shots_r, 'percent')} regular season"},
        {"label": "Win share, team with more threes", "value": more_p, "kind": "percent",
         "delta": more_p - more_r, "versus": f"vs {charts.fmt(more_r, 'percent')} regular season"},
        {"label": "Playoff games won by 20+", "value": lop_p, "kind": "percent",
         "delta": lop_p - lop_r, "versus": f"vs {charts.fmt(lop_r, 'percent')} regular season"},
    ],
    caption=f"Playoffs vs regular season, {range_label}; the share of shots is pooled over every game in the range "
            f"({int(shots.loc[PLAYOFFS, 'games']):,} playoff games, "
            f"{int(shots.loc[REGULAR, 'games']):,} regular-season games)",
)

for measure, title in (("share_of_shots", "Three-point share of shots: playoffs vs regular season"),
                       ("accuracy", "Three-point accuracy: playoffs vs regular season")):
    st.markdown(f"#### {title}")
    charts.show(charts.compare_lines(
        season_lines(by_season, measure), "season", "value", "line", kind="percent",
        highlight=PLAYOFFS, shade=SEASON_AXIS["shade"], tick_label=season_label,
        missing=NO_PLAYOFF_SEASONS + [MISSING_SEASON], missing_note=MISSING_NOTE,
    ))
st.caption("These two charts show every season and do not follow the season range.")

for column, title, figure in zip(
    st.columns(2),
    ("Win share of the team with more threes", "Share of games won by 20+"),
    (more_threes, lopsided),
):
    bars = game_type_bars(figure)
    with column:
        st.markdown(f"#### {title}")
        # The playoffs bar is highlighted by its label; ranked_bar sorts the bars largest first.
        charts.show(charts.ranked_bar(bars, "label", "value", kind="percent",
                                      highlight=bars["label"][0], top=2))
