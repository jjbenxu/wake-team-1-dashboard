"""The bottom line: drawn in design.md (Issues #17 and #31; AC-24, AC-26, AC-29, AC-30).

The first screen after the cover: a headline, four number tiles, one row per
brief question (A to D), each a heading, a one-sentence takeaway and the rule
that says which way it points, and then the recommendation panel. Every figure
comes from the metric functions the other screens use, so the numbers here are
the numbers there. Nothing on this page follows a filter.
"""

import pandas as pd
import streamlit as st

from dashboard import charts, db, metrics, theme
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


@st.cache_data(ttl=600)
def load_comparisons() -> pd.DataFrame:
    return metrics.evidence_comparisons(db.get_engine())


@st.cache_data(ttl=600)
def load_shorter_line() -> pd.DataFrame:
    return metrics.shorter_line_periods(db.get_engine())


def pct(value: float) -> str:
    return charts.fmt(value, "percent")


def moved(now_value: float, before: float) -> str:
    """'up from', 'down from' or 'level with', from the two figures as written on screen."""
    now_text, before_text = pct(now_value), pct(before)
    if now_text == before_text:
        return "level with"
    return "up from" if now_value > before else "down from"


def row(letter: str, question: str, source: str, takeaway: str, back_if: str, leave_if: str) -> None:
    """One row: its heading, its takeaway as the very next markdown, then its rule."""
    with st.container():
        st.markdown(f"**{letter}  {question}**  \n*{source}*")
        st.markdown(takeaway)
        st.caption(f"Points toward moving the line back if: {back_if}  \n"
                   f"Points toward leaving it if: {leave_if}")


EITHER_FAILS = "either part fails (a tie counts toward leaving it)."
POINTS = {"moving": "Points toward moving the line back", "leaving": "Points toward leaving it"}
LEANS = {
    "moving": "The evidence leans toward moving the line back.",
    "leaving": "The evidence leans toward leaving it.",
    "none": "The evidence shows no clear lean.",
}
HOW_MANY = {3: "Three of the four comparisons point", 4: "All four comparisons point"}
SIDES = {"moving": "toward moving it", "leaving": "toward leaving it"}


def lean_sentence(lean: str, directions: dict[str, str]) -> str:
    """The panel's closing line: the lean in bold, how many point that way, whose decision it is."""
    if lean == "none":
        count = "Two of the four comparisons point each way."
    else:
        agreeing = sum(1 for way in directions.values() if way == lean)
        count = f"{HOW_MANY[agreeing]} {SIDES[lean]}."
    return f"**{LEANS[lean]}** {count} The decision is Aubrey's."


def panel_row(letter: str, question: str, figures: str, direction: str) -> None:
    """One comparison in the recommendation panel: question, figures compared, which way it points."""
    name, compared, label = st.columns([2, 4, 2])
    name.markdown(f"{letter}  {question}")
    compared.markdown(figures)
    label.markdown(POINTS[direction])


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

theme.apply("bottom_line", "The bottom line")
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
    f"and {moved(shots_now, shots_earlier)} {pct(shots_earlier)} in {earlier}.",
    f"the {now} share is higher than the {earlier} share.",
    "it is the same or lower.")
row("B", "Do the best three-point teams win more?", "Q14, from Q4, Q12",
    f"{pct(top)} for the top five by accuracy in {now} vs {pct(rest)} for the rest; "
    f"the bottom five won {pct(bottom)}.",
    "the top five won a higher share than all other teams and the bottom five won less than half.",
    EITHER_FAILS)
row("C", "Are games more lopsided?", "Q14, from Q7",
    f"{pct(big_now)} won by 20+ in {now}, {moved(big_now, big_then)} {pct(big_then)} in {then}; "
    f"{pct(band_high)} where one team made 6+ more threes vs {pct(band_low)} for a gap of 0-2.",
    f"the share won by 20+ is higher in {now} than in {then} and higher in the 6-or-more "
    "gap band than in the 0-to-2 band.",
    EITHER_FAILS)
row("D", "Is the playoff picture different?", "Q14, from Q10",
    f"{range_label}: the team with more threes won {pct(more_p)} of playoff games and "
    f"{pct(more_r)} of regular-season games, and threes were {pct(shots_p)} of playoff shots "
    f"vs {pct(shots_r)} of regular-season shots.",
    "the playoff share of shots is higher than the regular-season share and the team with more "
    "threes won a higher share of playoff games than of regular-season games.",
    EITHER_FAILS)

# ---- the recommendation panel (question 16; AC-29, AC-30) ----------------------

# The panel prints the same figures that decide each direction: one frame for both.
comparisons = load_comparisons()
directions = metrics.comparison_directions(comparisons)
lean = metrics.evidence_lean(directions)
part = comparisons.set_index(["question", "part"])


def compared(question: str, number: int) -> tuple[str, str]:
    """One comparison part as written on screen: (the figure, what it is compared against)."""
    return pct(part.loc[(question, number), "value"]), pct(part.loc[(question, number), "against"])


(a_now, a_earlier), games_earlier = compared("A", 1), int(part.loc[("A", 1), "games"])
(b_top, b_rest), (b_bottom, _) = compared("B", 1), compared("B", 2)
(c_now, c_then), (c_high, c_low) = compared("C", 1), compared("C", 2)
(d_shots_p, d_shots_r), (d_more_p, d_more_r) = compared("D", 1), compared("D", 2)
bottom_half = "under half" if part.loc[("B", 2), "value"] < part.loc[("B", 2), "against"] else "not under half"
periods = load_shorter_line().set_index("period")["value"]

with st.container(border=True):
    charts.headline("Recommendation: which way the evidence leans")
    panel_row("A", "How far has shot selection shifted?",
              f"{a_now} of shots in {now} against {a_earlier} in {earlier} "
              f"(all games; {games_earlier:,} in {earlier})",
              directions["A"])
    panel_row("B", "Do the best teams win more?",
              f"Top five {b_top} against all other teams {b_rest}; bottom five {b_bottom}, {bottom_half}",
              directions["B"])
    panel_row("C", "More lopsided?",
              f"Won by 20+: {c_now} in {now} against {c_then} in {then}; "
              f"{c_high} (gap of 6+) against {c_low} (gap of 0 to 2)",
              directions["C"])
    panel_row("D", "Different in the playoffs?",
              f"Playoff share of shots {d_shots_p} against {d_shots_r}; "
              f"team with more threes won {d_more_p} against {d_more_r}",
              directions["D"])
    st.markdown(lean_sentence(lean, directions))
    st.caption(f"Background, not counted: the last time the line moved, {pct(periods['before'])} of shots "
               f"were threes before the shorter line, {pct(periods['during'])} during it and "
               f"{pct(periods['after'])} after. Playoffs for 1993-94, 1995-96 and 1999-00 are missing "
               "from the data.")
    st.caption("Fixed figures; nothing here changes with a filter. A tie counts toward leaving it.")
