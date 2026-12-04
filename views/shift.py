"""1. How far the shift has gone: drawn in design.md (Issue #18).

Headline, four number tiles and five charts. No filters: all 37 seasons show.
"""

import pandas as pd
import streamlit as st

from dashboard import charts, db, metrics
from dashboard.seasons import SEASON_AXIS, season_label, with_empty_2012

NOW = 2022             # 2022-23, the season the tiles and headline describe
FIRST_SEASON = 1985    # 1985-86, the comparison
PERIOD_LABELS = {"before": "Before the shorter line", "during": "During the shorter line",
                 "after": "After the shorter line"}


# Cached for ten minutes: every viewer shares one answer.
@st.cache_data(ttl=600)
def load_share_of_shots() -> pd.DataFrame:
    return metrics.league_share_of_shots(db.get_engine())


@st.cache_data(ttl=600)
def load_attempts() -> pd.DataFrame:
    return metrics.league_attempts_per_game(db.get_engine())


@st.cache_data(ttl=600)
def load_accuracy() -> pd.DataFrame:
    return metrics.league_accuracy(db.get_engine())


@st.cache_data(ttl=600)
def load_share_of_points() -> pd.DataFrame:
    return metrics.league_share_of_points(db.get_engine())


@st.cache_data(ttl=600)
def load_periods() -> pd.DataFrame:
    return metrics.shorter_line_periods(db.get_engine())


share_of_shots = load_share_of_shots()
attempts = load_attempts()
accuracy = load_accuracy()
share_of_points = load_share_of_points()
periods = load_periods()


def ends(data: pd.DataFrame) -> tuple[float, float]:
    """The figure in 1985-86 and in 2022-23."""
    by_season = data.set_index("season")["value"]
    return by_season[FIRST_SEASON], by_season[NOW]


shots_then, shots_now = ends(share_of_shots)
attempts_then, attempts_now = ends(attempts)
accuracy_then, accuracy_now = ends(accuracy)
points_then, points_now = ends(share_of_points)

st.title("1. How far the shift has gone")
charts.headline(
    f"Three-pointers went from {charts.fmt(shots_then, 'percent')} to "
    f"{charts.fmt(shots_now, 'percent')} of all shots.",
    "Regular season and playoffs, 1985-86 to 2022-23, both teams in every game. "
    "2012-13 is missing from the data.",
)

charts.kpi_row(
    [
        {"label": "Share of shots", "value": shots_now, "kind": "percent",
         "delta": shots_now - shots_then,
         "versus": f"vs {charts.fmt(shots_then, 'percent')} in {season_label(FIRST_SEASON)}"},
        {"label": "Attempts per game", "value": attempts_now, "kind": "decimal",
         "delta": attempts_now - attempts_then,
         "versus": f"vs {charts.fmt(attempts_then, 'decimal')} in {season_label(FIRST_SEASON)}"},
        {"label": "Accuracy", "value": accuracy_now, "kind": "percent",
         "delta": accuracy_now - accuracy_then,
         "versus": f"vs {charts.fmt(accuracy_then, 'percent')} in {season_label(FIRST_SEASON)}"},
        {"label": "Share of points", "value": points_now, "kind": "percent",
         "delta": points_now - points_then,
         "versus": f"vs {charts.fmt(points_then, 'percent')} in {season_label(FIRST_SEASON)}"},
    ],
    caption=f"{season_label(NOW)}; attempts are per team per game",
)

for title, data, kind in (
    ("Three-point share of shots", share_of_shots, "percent"),
    ("Three-point attempts per team per game", attempts, "decimal"),
    ("Three-point accuracy", accuracy, "percent"),
    ("Share of points from three-pointers", share_of_points, "percent"),
):
    st.markdown(f"#### {title}")
    by_season = with_empty_2012(data[["season", "value"]], [])
    charts.show(charts.trend_line(by_season, "season", "value", kind=kind, **SEASON_AXIS))

st.markdown("#### Three-point share of shots before, during and after the shorter line")
bars = periods.copy()
bars["label"] = [
    f"{PERIOD_LABELS[p]} ({season_label(a)} to {season_label(b)})"
    for p, a, b in zip(bars["period"], bars["first_season"], bars["last_season"])
]
during = bars.loc[bars["period"] == "during", "label"].iloc[0]
charts.show(charts.ranked_bar(bars, "label", "value", kind="percent", highlight=during, top=3))
st.caption(
    "Nine seasons, three each: 1991-92 to 1993-94, 1994-95 to 1996-97 and 1997-98 to 1999-00. "
    "The playoffs for 1993-94 (before), 1995-96 (during) and 1999-00 (after) are missing from the data."
)
