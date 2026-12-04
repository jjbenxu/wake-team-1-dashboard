"""The bottom line: drawn in design.md (Issue #17; AC-24, AC-26).

The first screen after the cover: a headline, four number tiles, and one row
per brief question (A to D), each a heading and a one-sentence takeaway. Every
figure comes from the metric functions the other screens use, so the numbers
here are the numbers there. The "Back if / Leave if" lines and the
recommendation panel belong to a later Issue (AC-29, AC-30).
"""

import pandas as pd
import streamlit as st

from dashboard import charts, db, metrics
from dashboard.seasons import season_label

FIRST, NOW, EARLIER = 1985, 2022, 2017          # 1985-86, 2022-23, 2017-18
RANGE_FIRST, RANGE_LAST = 2013, 2022            # row D: 2013-14 to 2022-23
PLAYOFFS, REGULAR = "Playoffs", "Regular Season"


# Cached for ten minutes: every viewer shares one answer.
@st.cache_data(ttl=600)
def load_share_of_shots() -> pd.DataFrame:
    return metrics.league_share_of_shots(db.get_engine())


@st.cache_data(ttl=600)
def load_groups() -> pd.DataFrame:
    return metrics.win_share_by_group(db.get_engine())


@st.cache_data(ttl=600)
def load_margins() -> pd.DataFrame:
    return metrics.margins_by_season(db.get_engine())


@st.cache_data(ttl=600)
def load_bands() -> pd.DataFrame:
    return metrics.margins_by_three_point_gap(db.get_engine())


@st.cache_data(ttl=600)
def load_more_threes() -> pd.DataFrame:
    return metrics.more_threes_win_share_by_type(db.get_engine(), RANGE_FIRST, RANGE_LAST)


@st.cache_data(ttl=600)
def load_range_shots() -> pd.DataFrame:
    return metrics.share_of_shots_by_type(db.get_engine(), RANGE_FIRST, RANGE_LAST)


def pct(value: float) -> str:
    return charts.fmt(value, "percent")


def moved(now_value: float, before: float) -> str:
    """'up from', 'down from' or 'level with', from the two figures as written on screen."""
    now_text, before_text = pct(now_value), pct(before)
    if now_text == before_text:
        return "level with"
    return "up from" if now_value > before else "down from"


def row(letter: str, question: str, source: str, takeaway: str) -> None:
    """One row: its heading, then its takeaway as the very next markdown."""
    with st.container():
        st.markdown(f"**{letter}  {question}**  \n*{source}*")
        st.markdown(takeaway)


# ---- the figures -------------------------------------------------------------

shots = load_share_of_shots().set_index("season")["value"]
shots_then, shots_earlier, shots_now = shots[FIRST], shots[EARLIER], shots[NOW]

# Win share by team group in 2022-23, with teams ranked by three-point accuracy.
all_groups = load_groups()
accuracy_now = all_groups[(all_groups["measure"] == "accuracy") & (all_groups["season"] == NOW)]
win_share = accuracy_now.set_index("team_group")["value"]
top, rest, bottom = win_share["top"], win_share["rest"], win_share["bottom"]

margins = load_margins().set_index("season")["lopsided_share"]
big_then, big_now = margins[FIRST], margins[NOW]
bands = load_bands().set_index("band")["lopsided_share"]
band_high, band_low = bands["6 or more"], bands["0 to 2"]

more = load_more_threes().set_index("season_type")["value"]
range_shots = load_range_shots().set_index("season_type")["value"]
more_p, more_r = more[PLAYOFFS], more[REGULAR]
shots_p, shots_r = range_shots[PLAYOFFS], range_shots[REGULAR]

then, now, earlier = season_label(FIRST), season_label(NOW), season_label(EARLIER)
range_label = f"{season_label(RANGE_FIRST)} to {season_label(RANGE_LAST)}"

# ---- the screen --------------------------------------------------------------

st.title("The bottom line")
charts.headline(
    f"Three-pointers went from {pct(shots_then)} to {pct(shots_now)} of shots, "
    "and the figures below show what goes with that. The call is yours.",
    f"Regular season and playoff games, {then} to {now}. The figures are fixed; there are no filters.",
)

charts.kpi_row(
    [
        {"label": "3-pt share of shots", "value": shots_now, "kind": "percent",
         "delta": shots_now - shots_then, "versus": f"vs {pct(shots_then)} in {then}"},
        {"label": "Top five win share", "value": top, "kind": "percent",
         "delta": top - bottom, "versus": f"vs {pct(bottom)} bottom five"},
        {"label": "Games won by 20+", "value": big_now, "kind": "percent",
         "delta": big_now - big_then, "versus": f"vs {pct(big_then)} in {then}"},
        {"label": "Playoff win, more 3s", "value": more_p, "kind": "percent",
         "delta": more_p - more_r, "versus": f"vs {pct(more_r)} regular season"},
    ],
    caption=f"{now} for the first three; {range_label} for the fourth. "
            "Top five and bottom five are ranked by three-point accuracy.",
)

row("A", "How far has shot selection shifted?", "Q14, from Q1",
    f"{pct(shots_now)} of shots in {now}, {moved(shots_now, shots_then)} {pct(shots_then)} in {then} "
    f"and {moved(shots_now, shots_earlier)} {pct(shots_earlier)} in {earlier}.")
row("B", "Do the best three-point teams win more?", "Q14, from Q4, Q12",
    f"{pct(top)} for the top five by accuracy in {now} vs {pct(rest)} for the rest; "
    f"the bottom five won {pct(bottom)}.")
row("C", "Are games more lopsided?", "Q14, from Q7",
    f"{pct(big_now)} won by 20+ in {now}, {moved(big_now, big_then)} {pct(big_then)} in {then}; "
    f"{pct(band_high)} where one team made 6+ more threes vs {pct(band_low)} for a gap of 0-2.")
row("D", "Is the playoff picture different?", "Q14, from Q10",
    f"{range_label}: the team with more threes won {pct(more_p)} of playoff games and "
    f"{pct(more_r)} of regular-season games, and threes were {pct(shots_p)} of playoff shots "
    f"vs {pct(shots_r)} of regular-season shots.")
