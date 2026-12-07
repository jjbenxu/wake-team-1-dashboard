"""2. Whether three-point shooting wins: drawn in design.md (Issue #19).

Headline, four number tiles, three season-by-season charts and four team
tables. The Season select box in the sidebar (Issue #23) moves the tiles and
the four tables only; the headline and the season-by-season charts never move.
"""

import pandas as pd
import streamlit as st

from dashboard import charts, db, metrics, theme
from dashboard.seasons import SEASON_AXIS, season_label, with_empty_2012

SEASON = 2022          # 2022-23, the season the headline describes and the filter starts on
FIRST_SEASON = 1985    # 1985-86, the comparison for the more-threes tile
GROUP_NAMES = {"top": "Top five", "rest": "All other teams", "bottom": "Bottom five"}


# Cached for ten minutes: every viewer shares one answer.
@st.cache_data(ttl=600)
def load_groups() -> pd.DataFrame:
    return metrics.win_share_by_group(db.get_engine())


@st.cache_data(ttl=600)
def load_more_threes() -> pd.DataFrame:
    return metrics.more_threes_win_share(db.get_engine())


@st.cache_data(ttl=600)
def load_teams(season: int, measure: str, end: str) -> pd.DataFrame:
    """Five teams from one end ("top" or "bottom") of the season's ranking."""
    ranked = metrics.top_five_teams if end == "top" else metrics.bottom_five_teams
    return ranked(db.get_engine(), season, measure)


def share(groups: pd.DataFrame, measure: str, group: str, season: int) -> float:
    row = groups[(groups["measure"] == measure) & (groups["team_group"] == group)
                 & (groups["season"] == season)]
    return float(row["value"].iloc[0])


groups = load_groups()
more_threes = load_more_threes()

# The Season filter: a fixed list in the sidebar, no typing. It offers every
# season that has figures (so 2012-13, with no regular season, is not offered).
seasons = sorted(int(s) for s in groups["season"].unique())
season = st.sidebar.selectbox(
    "Season", seasons, index=seasons.index(SEASON), format_func=season_label, key="season",
)

# The headline is fixed on 2022-23; the tiles follow the picked season.
headline_top, headline_rest = (share(groups, "accuracy", g, SEASON) for g in ("top", "rest"))
top_acc, rest_acc = share(groups, "accuracy", "top", season), share(groups, "accuracy", "rest", season)
top_att, rest_att = share(groups, "attempts", "top", season), share(groups, "attempts", "rest", season)
bottom_acc = share(groups, "accuracy", "bottom", season)
threes_now = float(more_threes.loc[more_threes["season"] == season, "value"].iloc[0])
threes_then = float(more_threes.loc[more_threes["season"] == FIRST_SEASON, "value"].iloc[0])
season_text = season_label(season)

theme.apply("wins", "Question 02 · Winning")
st.title("2. Whether three-point shooting wins")
charts.headline(
    f"In {season_label(SEASON)} the top five three-point teams won "
    f"{charts.fmt(headline_top, 'percent')} of games, "
    f"all other teams {charts.fmt(headline_rest, 'percent')}.",
    "Win share = games won / games played, regular season, teams pooled by group. "
    "Top and bottom five are ranked each season on three-point accuracy or attempts per game. "
    "\"All other teams\" means every team outside the top five, the bottom five included.",
)

charts.kpi_row(
    [
        {"label": "Top 5 by accuracy", "value": top_acc, "kind": "percent",
         "delta": top_acc - rest_acc, "versus": f"vs {charts.fmt(rest_acc, 'percent')} all other teams"},
        {"label": "Top 5 by attempts", "value": top_att, "kind": "percent",
         "delta": top_att - rest_att, "versus": f"vs {charts.fmt(rest_att, 'percent')} all other teams"},
        {"label": "Bottom 5 by accuracy", "value": bottom_acc, "kind": "percent",
         "delta": bottom_acc - rest_acc,
         "versus": f"vs {charts.fmt(rest_acc, 'percent')} all other teams"},
        {"label": "Team with more 3s", "value": threes_now, "kind": "percent",
         "delta": threes_now - threes_then,
         "versus": f"vs {charts.fmt(threes_then, 'percent')} in {season_label(FIRST_SEASON)}"},
    ],
    caption=f"Win share in {season_text}",
)

for measure, title in (("accuracy", "Win share by three-point accuracy"),
                       ("attempts", "Win share by three-point attempts per game")):
    st.markdown(f"#### {title}")
    data = groups[groups["measure"] == measure].copy()
    data["line"] = data["team_group"].map(GROUP_NAMES)
    data = with_empty_2012(data, ["measure", "team_group", "line"])
    # Draw (and list) the lines top, rest, bottom: charts.compare_lines keeps the
    # order the lines first appear, so put them in that order, season by season.
    data["order"] = data["team_group"].map({g: i for i, g in enumerate(GROUP_NAMES)})
    data = data.sort_values(["season", "order"], kind="stable")
    charts.show(charts.compare_lines(
        data, "season", "value", "line", kind="percent", highlight="Top five", **SEASON_AXIS,
    ))

# The season's teams: top five and bottom five, side by side by measure.
st.markdown(f"#### The teams behind the lines, {season_text}")
# (measure, how it reads in the table title, how its value is written)
TEAM_TABLE_MEASURES = [("accuracy", "accuracy", "percent"),
                       ("attempts", "attempts per game", "decimal")]
for end in ("top", "bottom"):
    for column, (measure, label, kind) in zip(st.columns(2), TEAM_TABLE_MEASURES):
        with column:
            st.markdown(f"**{end.capitalize()} five by {label}**")
            charts.team_table(load_teams(season, measure, end), kind)

st.markdown("#### Win share of the team that made more three-pointers")
trend = with_empty_2012(more_threes, [])  # one line, so no group columns
charts.show(charts.trend_line(
    trend, "season", "value", kind="percent",
    reference=(0.5, "50%: a coin flip"), **SEASON_AXIS,
))
st.caption(
    "Unlike the two charts above, this one counts regular-season and playoff games "
    "(games where both teams made the same number of threes are left out)."
)
