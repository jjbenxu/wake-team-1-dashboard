"""3. Whether games are more lopsided: drawn in design.md (Issue #21).

Headline, three number tiles and five charts. No filters: all 37 seasons show.
"""

import pandas as pd
import streamlit as st

from dashboard import charts, db, metrics, theme
from dashboard.seasons import SEASON_AXIS, season_label, with_empty_2012

NOW = 2022             # 2022-23, the season the tiles and headline describe
FIRST_SEASON = 1985    # 1985-86, the comparison
GROUP_NAMES = {"top": "Top five", "rest": "All other teams"}
BAND_LABELS = {"0 to 2": "0 to 2 threes apart", "3 to 5": "3 to 5 threes apart",
               "6 or more": "6 or more threes apart"}


# Cached for ten minutes: every viewer shares one answer.
@st.cache_data(ttl=600)
def load_margins() -> pd.DataFrame:
    return metrics.margins_by_season(db.get_engine())


@st.cache_data(ttl=600)
def load_bands() -> pd.DataFrame:
    return metrics.margins_by_three_point_gap(db.get_engine())


@st.cache_data(ttl=600)
def load_lopsided_wins() -> pd.DataFrame:
    return metrics.lopsided_wins_by_group(db.get_engine())


margins = load_margins().set_index("season")
bands = load_bands().set_index("band")
wins = load_lopsided_wins()

margin_now, margin_then = margins.loc[NOW, "average_margin"], margins.loc[FIRST_SEASON, "average_margin"]
share_now, share_then = margins.loc[NOW, "lopsided_share"], margins.loc[FIRST_SEASON, "lopsided_share"]
share_wide, share_narrow = bands.loc["6 or more", "lopsided_share"], bands.loc["0 to 2", "lopsided_share"]

theme.apply("lopsided", "Question 03 · Lopsided games")
st.title("3. Whether games are more lopsided")
charts.headline(
    f"Games won by 20+ points rose from {charts.fmt(share_then, 'percent')} to "
    f"{charts.fmt(share_now, 'percent')}, and reach {charts.fmt(share_wide, 'percent')} "
    "when one team out-makes the other by 6+ threes.",
    "Lopsided = a game won by 20 or more points, measured by final margin (the data does not show "
    "when a game was decided). Regular season and playoffs, 1985-86 to 2022-23. "
    "The three-point gap is the difference in threes made by the two teams in a game.",
)

charts.kpi_row(
    [
        {"label": "Average winning margin", "value": margin_now, "kind": "decimal",
         "delta": margin_now - margin_then,
         "versus": f"vs {charts.fmt(margin_then, 'decimal')} pt in {season_label(FIRST_SEASON)}"},
        {"label": "Games won by 20+", "value": share_now, "kind": "percent",
         "delta": share_now - share_then,
         "versus": f"vs {charts.fmt(share_then, 'percent')} in {season_label(FIRST_SEASON)}"},
        {"label": "Lopsided when out-made by 6+", "value": share_wide, "kind": "percent",
         "delta": share_wide - share_narrow,
         "versus": f"vs {charts.fmt(share_narrow, 'percent')} at 0 to 2"},
    ],
    caption=f"{season_label(NOW)} (the gap tile pools all seasons)",
)

by_season = with_empty_2012(margins.reset_index(), [])

st.markdown("#### Average winning margin")
charts.show(charts.trend_line(
    by_season.assign(value=by_season["average_margin"]), "season", "value", kind="decimal", **SEASON_AXIS))

st.markdown("#### Share of games won by 20+ points")
charts.show(charts.trend_line(
    by_season.assign(value=by_season["lopsided_share"]), "season", "value", kind="percent", **SEASON_AXIS))

st.markdown("#### Lopsided share by three-point gap")
gap_bars = bands.reset_index()
gap_bars["label"] = [
    f"{BAND_LABELS[b]} ({int(n):,} games): avg margin {charts.fmt(m, 'decimal')}"
    for b, m, n in zip(gap_bars["band"], gap_bars["average_margin"], gap_bars["games"])
]
charts.show(charts.ranked_bar(gap_bars, "label", "lopsided_share", kind="percent", top=3))

for measure, title in (("accuracy", "Share of wins by 20+, by three-point accuracy"),
                       ("attempts", "Share of wins by 20+, by three-point attempts per game")):
    st.markdown(f"#### {title}")
    data = wins[wins["measure"] == measure].copy()
    data["line"] = data["team_group"].map(GROUP_NAMES)
    data = with_empty_2012(data, ["measure", "team_group", "line"])
    # compare_lines keeps the order lines first appear: top five, then all other teams.
    data["order"] = data["team_group"].map({g: i for i, g in enumerate(GROUP_NAMES)})
    data = data.sort_values(["season", "order"], kind="stable")
    charts.show(charts.compare_lines(
        data, "season", "value", "line", kind="percent", highlight="Top five", **SEASON_AXIS))

st.caption(
    "Share of a group's wins that were by 20+ points, regular season only. Top five are ranked each "
    "season on three-point accuracy or attempts per game. \"All other teams\" means every team "
    "outside the top five, the bottom five included."
)
