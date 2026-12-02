"""Mockup of every screen, with made-up numbers. Run it with:  streamlit run mockup.py

It never connects to the database. Values are invented but plausible; where
spec.md gives a figure (for example 38.8% of shots in 2022-23) the mockup uses
it. Every headline, tile and chart goes through dashboard/charts.py, so the
look is the dashboard's real look. design.md draws each screen.
"""

import numpy as np
import pandas as pd
import streamlit as st

from dashboard import charts
from dashboard.charts import fmt

st.set_page_config(page_title="Courtside: the three-point line", layout="wide")

# ---------------------------------------------------------------------------
# Made-up data. A season is named by the year it started: 2022 is 2022-23.
# ---------------------------------------------------------------------------
YEARS = [y for y in range(1985, 2023)]  # 2012 is in the list; its values are blank
MISSING = [2012]
NO_PLAYOFFS = [1993, 1995, 1999, 2001, 2005]
SHORT_LINE = (1993.5, 1996.5, "League moved the line in, 1994-95 to 1996-97")
# Missing from the data: playoffs for these seasons (1993-94, 1995-96, 1999-00,
# 2001-02, 2005-06) and the whole 2012-13 season, which has no regular season either.
MISSING_NOTE = ("Missing from the data: playoffs 1993-94, 1995-96, 1999-00, 2001-02, 2005-06; "
                "regular season 2012-13")
rng = np.random.default_rng(6020)


def label(year: int) -> str:
    return f"{year}-{str(year + 1)[2:]}"


def curve(anchors: dict, noise: float = 0.0) -> pd.Series:
    """A season-by-season series that passes through the anchor points."""
    xs, ys = zip(*sorted(anchors.items()))
    values = np.interp(YEARS, xs, ys) + rng.normal(0, noise, len(YEARS))
    series = pd.Series(values, index=YEARS)
    for year, value in anchors.items():
        series[year] = value
    series[MISSING] = np.nan
    return series


share = curve({1985: .038, 1991: .09, 1993: .115, 1994: .18, 1995: .21, 1996: .215,
               1997: .17, 1999: .165, 2005: .18, 2010: .22, 2015: .28, 2019: .36, 2022: .388})
attempts = share * 88.0
# Confirmed three-point attempts per team per game (Adan): 9.9 in 1993-94, 15.3 in
# 1994-95, 16.8 in 1996-97, 12.7 in 1997-98. 1995-96 sits between its neighbors.
for _year, _value in {1993: 9.9, 1994: 15.3, 1995: 16.05, 1996: 16.8, 1997: 12.7}.items():
    attempts[_year] = _value
accuracy = curve({1985: .286, 1990: .33, 1994: .355, 1999: .345, 2010: .355, 2022: .360}, .003)
avg_pts = pd.Series(np.interp(YEARS, [1985, 2022], [110, 112]), index=YEARS)
pts_share = 3 * attempts * accuracy / avg_pts
more3_win = curve({1985: .428, 1995: .52, 2005: .58, 2015: .64, 2022: .669}, .012)
margin = curve({1985: 10.8, 2022: 11.2}, .35)
lopsided = curve({1985: .128, 2022: .156}, .007)

# Win share of top five, the rest of the league and the bottom five.
win = {
    "accuracy": {
        "Top five": curve({1985: .52, 2015: .688, 2022: .585}, .02),
        "All other teams": curve({1985: .49, 2015: .462, 2022: .483}, .006),
        "Bottom five": curve({1985: .46, 2015: .459, 2022: .38}, .02),
    },
    "attempts": {
        "Top five": curve({1985: .51, 2015: .637, 2022: .571}, .02),
        "All other teams": curve({1985: .495, 2015: .473, 2022: .486}, .006),
        "Bottom five": curve({1985: .48, 2015: .483, 2022: .488}, .02),
    },
}
# Share of wins that were by 20 points or more.
wins20 = {
    "accuracy": {
        "Top five": curve({1985: .12, 2015: .17, 2022: .167}, .01),
        "All other teams": curve({1985: .125, 2015: .134, 2022: .154}, .006),
    },
    "attempts": {
        "Top five": curve({1985: .125, 2015: .18, 2022: .171}, .01),
        "All other teams": curve({1985: .125, 2015: .132, 2022: .153}, .006),
    },
}
# Playoffs: a little different from the regular season; blank where the playoff games are missing.
po_share = (share + rng.normal(0.004, .004, len(YEARS))).where(~share.isna())
po_share[2022] = .393
rs_share = share.copy()
rs_share[2022] = .387
po_acc = accuracy - .005
po_acc[2022], rs_acc = .351, accuracy.copy()
rs_acc[2022] = .361
for y in NO_PLAYOFFS:  # only the playoff lines have gaps; those regular seasons are in the data
    for s in (po_share, po_acc):
        s[y] = np.nan
po_win = (more3_win + rng.normal(.01, .03, len(YEARS))).where(~more3_win.isna())
po_lop = (lopsided + rng.normal(.03, .03, len(YEARS))).clip(.05).where(~lopsided.isna())
for y in NO_PLAYOFFS:
    po_win[y] = po_lop[y] = np.nan


def long(series_by_group: dict) -> pd.DataFrame:
    """Several series into one table with a Season, Value and Group column."""
    frames = [pd.DataFrame({"Season": YEARS, "Value": s.values, "Group": g})
              for g, s in series_by_group.items()]
    return pd.concat(frames, ignore_index=True)


def one(series: pd.Series) -> pd.DataFrame:
    return pd.DataFrame({"Season": YEARS, "Value": series.values})


def season_lines(series: pd.Series, kind: str = "percent", reference=None):
    charts.show(charts.trend_line(one(series), "Season", "Value", kind=kind,
                                  shade=SHORT_LINE, missing=MISSING, reference=reference,
                                  tick_label=label))


def season_band(series: pd.Series, kind: str = "percent"):
    charts.show(charts.trend_line(one(series), "Season", "Value", kind=kind,
                                  shade=SHORT_LINE, missing=MISSING, tick_label=label))


def groups(series_by_group: dict, highlight: str, kind: str = "percent", playoffs: bool = False):
    """playoffs: the chart has a playoff line, so the missing playoff seasons are flagged too."""
    missing = sorted(MISSING + NO_PLAYOFFS) if playoffs else MISSING
    charts.show(charts.compare_lines(long(series_by_group), "Season", "Value", "Group",
                                     kind=kind, highlight=highlight, shade=SHORT_LINE,
                                     missing=missing, tick_label=label,
                                     missing_note=MISSING_NOTE if playoffs else None))


def banner():
    st.warning("Mockup: made-up numbers")


# ---------------------------------------------------------------------------
# Cover
# ---------------------------------------------------------------------------
VERDICT_PLACEHOLDER = "Verdict comes from the real data"


def claim_card(claim: str, figure: str, page_key: str, link_label: str, note: str = "") -> None:
    """One claim from the brief: its words, a spec figure, a verdict placeholder, a link."""
    with st.container(border=True):
        st.markdown(f"**{claim}**")
        st.write(figure)
        if note:
            st.caption(note)
        st.caption(VERDICT_PLACEHOLDER)
        st.page_link(PAGES[page_key], label=link_label)


def cover():
    banner()
    st.title("Should the three-point line move back?")
    st.caption("Courtside Basketball · Prepared for Aubrey Lamar · Rules review, June 18")
    st.caption("Database: courtside")
    st.info("Regular season and playoff games only, 1985-86 to 2022-23. "
            "Preseason and All-Star games excluded.")
    st.subheader("The three claims behind the proposal")
    one_col, two_col, three_col = st.columns(3)
    with one_col:
        claim_card("The game has become over-reliant on the long-range shot",
                   "Threes were 3.8% of shots in 1985-86 and 38.8% in 2022-23.",
                   "shift", "1. How far the shift has gone")
    with two_col:
        claim_card("Clubs cannot succeed without it",
                   "In 2022-23 the top five teams by three-point accuracy won 58.5% of games; "
                   "the bottom five won 38.0%, and the bottom five by attempts won 48.8%.",
                   "wins", "2. Whether three-point shooting wins")
    with three_col:
        claim_card("Too many games are decided early",
                   "Games won by 20 or more points were 12.8% of games in 1985-86 and 15.6% in 2022-23.",
                   "lopsided", "3. Whether games are more lopsided",
                   note="Measured by final margin; the data does not show when a game was decided.")
    st.subheader("Go to a section")
    links = st.columns(5)
    for column, (key, text) in zip(links, [
            ("bottom-line", "The bottom line"), ("shift", "1. How far the shift has gone"),
            ("wins", "2. Whether three-point shooting wins"),
            ("lopsided", "3. Whether games are more lopsided"),
            ("playoffs", "4. Whether the playoffs differ")]):
        with column:
            st.page_link(PAGES[key], label=text)
    st.subheader("The stakeholder brief")
    with st.container(border=True):
        st.markdown(
            """
**From:** Aubrey Lamar, Head of League Operations, Courtside Basketball<br>
**To:** Team Slow Burn, Analytics<br>
**Subject:** Evidence for the three-point line proposal ahead of the rules review

Team,

The annual rules review convenes on June 18, and the competition committee has asked me to bring a recommendation on one proposal: moving the three-point line back. It is the most consequential change on this year's agenda, and I intend to make the recommendation on evidence, not on opinion.

The case for the change rests on the view that the modern game has become over-reliant on the long-range shot, that clubs cannot succeed without it, and that it is producing too many games decided early. I have heard all three claims many times and have not seen any of them demonstrated.

To make the call, I need answers to four questions:

1. **How has shot selection shifted over the modern era?**
2. **Do the best three-point shooting teams win more?**
3. **Are strong three-point teams making games more lopsided?**
4. **Does any of this look different in the playoffs than in the regular season?**

One requirement: limit the analysis to regular season and playoff games. Preseason and All-Star games are exhibitions, and the committee will not accept conclusions drawn from them.

I will have limited time in front of the committee, so I need something I can use to make a clear call.

Regards,
Aubrey Lamar
""",
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# The bottom line
# ---------------------------------------------------------------------------
def bottom_line():
    banner()
    st.title("The bottom line")
    charts.headline(
        "Three-pointers went from 3.8% to 38.8% of shots; the four answers below "
        "lay out what goes with that, and the call is yours.",
        "Fixed figures: 1985-86, 2022-23 and the last ten seasons (2013-14 to 2022-23). "
        "Regular-season and playoff games only. No filters.",
    )
    charts.kpi_row(caption="2022-23, except the playoff tile (2013-14 to 2022-23). Each change is against the comparison shown.", tiles=[
        {"label": "Three-point share", "value": .388, "kind": "percent",
         "delta": .388 - .038, "versus": "vs 3.8% in 1985-86"},
        {"label": "Top-five win share", "value": .585, "kind": "percent",
         "delta": .585 - .380, "versus": "vs 38.0% bottom five"},
        {"label": "Games won by 20+", "value": .156, "kind": "percent",
         "delta": .156 - .128, "versus": "vs 12.8% in 1985-86"},
        {"label": "Playoff win share", "value": .674, "kind": "percent",
         "delta": .674 - .657, "versus": "vs 65.7% regular season"},
    ])
    rows = [
        ("A", "How has shot selection shifted over the modern era?",
         "Three-pointers are now 38.8% of shots, up from 3.8% in 1985-86 and from 33.8% in 2017-18.",
         "the share of shots in 2022-23 is higher than in 2017-18, five seasons earlier.",
         "it is the same or lower."),
        ("B", "Do the best three-point shooting teams win more?",
         "In 2022-23 the top five teams by accuracy won 58.5% of their games against 48.3% for the rest "
         "of the league, and the bottom five won 38.0%.",
         "in 2022-23 the top five by accuracy won a higher share than the rest of the league and the "
         "bottom five won less than half.",
         "either part fails; a tie counts toward leaving it."),
        ("C", "Are strong three-point teams making games more lopsided?",
         "Games won by 20 points or more went from 12.8% of games in 1985-86 to 15.6% in 2022-23; "
         "they are 25.1% where one team made 6 or more threes more, against 11.8% where the gap was 0 to 2.",
         "the share won by 20+ points is higher in 2022-23 than in 1985-86 and higher in the "
         "6-or-more gap band than in the 0-to-2 band.",
         "either part fails; a tie counts toward leaving it."),
        ("D", "Does any of this look different in the playoffs?",
         "From 2013-14 to 2022-23 the team that made more threes won 67.4% of playoff games and 65.7% of regular-season games, "
         "and threes were 36.1% of playoff shots against 33.9% of regular-season shots.",
         "over 2013-14 to 2022-23 the playoff share of shots is higher than the regular-season share "
         "and the team that made more threes won a higher share of playoff games than of regular-season games.",
         "either part fails; a tie counts toward leaving it."),
    ]
    for letter, question, takeaway, back, leave in rows:
        with st.container(border=True):
            st.markdown(f"**{letter}. {question}**")
            st.write(takeaway)
            st.caption(f"Points toward moving the line back if: {back}  \n"
                       f"Points toward leaving it if: {leave}")
    recommendation_panel()


# The four comparisons behind the recommendation panel (question 16). The figures
# are the fixed ones in spec.md (AC-29); "toward" applies the spec's rule for each.
LEAN_COMPARISONS = [
    ("A", "How far has shot selection shifted?",
     "Three-point share of shots: 38.8% in 2022-23 against 33.8% in 2017-18, five seasons "
     "earlier (all games; 1,312 games in 2017-18).",
     .388 > .338),
    ("B", "Do the best three-point teams win more?",
     "In 2022-23 the top five by accuracy won 58.5% of games against 48.3% for the rest "
     "of the league; the bottom five won 38.0%, under half.",
     .585 > .483 and .380 < .5),
    ("C", "Are games more lopsided?",
     "Games won by 20+ points: 15.6% in 2022-23 against 12.8% in 1985-86; 25.1% where one "
     "team made 6 or more threes more, against 11.8% where the gap was 0 to 2.",
     .156 > .128 and .251 > .118),
    ("D", "Is the playoff picture different?",
     "2013-14 to 2022-23: threes were 36.1% of playoff shots against 33.9% in the regular "
     "season; the team that made more threes won 67.4% of playoff games against 65.7%.",
     .361 > .339 and .674 > .657),
]


def recommendation_panel():
    """Under the four lines: which way each comparison points, and which way the evidence leans."""
    moving = sum(1 for *_, toward in LEAN_COMPARISONS if toward)
    leaving = len(LEAN_COMPARISONS) - moving
    if moving >= 3:
        lean = "leans toward moving the line back"
    elif leaving >= 3:
        lean = "leans toward leaving it"
    else:
        lean = "shows no clear lean"
    with st.container(border=True):
        st.subheader("Recommendation: which way the evidence leans")
        for letter, question, figures, toward in LEAN_COMPARISONS:
            name, detail, verdict = st.columns([2, 5, 2])
            name.markdown(f"**{letter}. {question}**")
            detail.write(figures)
            verdict.markdown("**Points toward moving the line back**" if toward
                             else "**Points toward leaving it**")
        count = "All four comparisons" if moving == 4 else f"{moving} of the four comparisons"
        st.markdown(f"**The evidence {lean}.** {count} point toward moving the line back. "
                    "The decision is Aubrey's.")
        st.caption("Background, not counted in the lean. The last time the line moved, the share of "
                   "shots was 10.3% before the shorter line (1991-92 to 1993-94), 20.2% during it "
                   "(1994-95 to 1996-97) and 16.5% after the line moved back (1997-98 to 1999-00). "
                   "Playoff games for 1993-94, 1995-96 and 1999-00 are missing from the data.")
        st.caption("Fixed figures: nothing in this panel changes with the season filter or range. "
                   "A tie counts toward leaving it.")


# ---------------------------------------------------------------------------
# 1. How far the shift has gone
# ---------------------------------------------------------------------------
def shift():
    banner()
    st.title("1. How far the shift has gone")
    charts.headline("Three-pointers went from 3.8% to 38.8% of all shots.",
                    "Both teams' shots, regular season and playoffs, 1985-86 to 2022-23. "
                    "Season = the year it started. 2012-13 is missing from the data.")
    charts.kpi_row(caption="2022-23, each against 1985-86.", tiles=[
        {"label": "Share of shots", "value": .388, "kind": "percent", "delta": .35, "versus": "vs 3.8% in 1985-86"},
        {"label": "Attempts per game", "value": 34.2, "kind": "decimal", "delta": 30.8, "versus": "vs 3.4 in 1985-86"},
        {"label": "Accuracy", "value": .360, "kind": "percent", "delta": .074, "versus": "vs 28.6% in 1985-86"},
        {"label": "Share of points", "value": .323, "kind": "percent", "delta": .297, "versus": "vs 2.6% in 1985-86"},
    ])
    left, right = st.columns(2)
    with left:
        charts.headline("Threes are 38.8% of shots, up from 3.8%",
                        "Three-point attempts / all shots, both teams. Question 1.")
        season_band(share)
    with right:
        charts.headline("A team now attempts 34.2 threes a game, up from 3.4",
                        "Three-point attempts per team per game. Question 1.")
        season_band(attempts, kind="decimal")
    left, right = st.columns(2)
    with left:
        charts.headline("Accuracy rose from 28.6% to 36.0%",
                        "Threes made / threes attempted, both teams. Question 2.")
        season_band(accuracy)
    with right:
        charts.headline("Threes now supply 32.3% of points, up from 2.6%",
                        "3 x threes made / points scored, both teams. Question 2.")
        season_band(pts_share)
    charts.headline("With the shorter line, threes were 20.2% of shots, against 10.3% before and 16.5% after",
                    "Share of shots pooled over three seasons each: 1991-92 to 1993-94, "
                    "1994-95 to 1996-97, 1997-98 to 1999-00. Question 3.")
    periods = pd.DataFrame({
        "Period": ["Before (1991-92 to 1993-94)", "During (1994-95 to 1996-97)", "After (1997-98 to 1999-00)"],
        "Share": [.103, .202, .165]})
    charts.show(charts.ranked_bar(periods, "Period", "Share", kind="percent",
                                  highlight="During (1994-95 to 1996-97)"))
    st.caption("Each period lacks one playoff year: 1993-94 (before), 1995-96 (during) and 1999-00 (after) are missing from the data.")


# ---------------------------------------------------------------------------
# 2. Whether three-point shooting wins
# ---------------------------------------------------------------------------
TEAMS = ["Philadelphia 76ers", "Golden State Warriors", "LA Clippers", "Denver Nuggets",
         "Brooklyn Nets", "Boston Celtics", "Dallas Mavericks", "Milwaukee Bucks", "Utah Jazz",
         "Houston Rockets", "Chicago Bulls", "San Antonio Spurs", "Miami Heat", "Phoenix Suns",
         "Atlanta Hawks", "Toronto Raptors", "Detroit Pistons", "Orlando Magic", "Indiana Pacers",
         "Memphis Grizzlies"]


def team_tables(year: int) -> dict:
    """Made-up top-five and bottom-five tables for one season."""
    if year == 2022:
        acc_top = [("Philadelphia 76ers", .387, 54), ("Golden State Warriors", .385, 44),
                   ("LA Clippers", .381, 44), ("Denver Nuggets", .379, 53), ("Brooklyn Nets", .378, 45)]
        vol_top = [("Golden State Warriors", 43.2, 44), ("Boston Celtics", 42.6, 57),
                   ("Dallas Mavericks", 41.0, 38), ("Milwaukee Bucks", 40.3, 58), ("Utah Jazz", 37.8, 37)]
        acc_bot = [("Houston Rockets", .333, 22), ("Orlando Magic", .340, 34), ("Detroit Pistons", .342, 17),
                   ("San Antonio Spurs", .344, 22), ("Chicago Bulls", .346, 40)]
        vol_bot = [("Memphis Grizzlies", 32.0, 51), ("Detroit Pistons", 31.5, 17),
                   ("Orlando Magic", 31.1, 34), ("Chicago Bulls", 30.9, 40), ("Miami Heat", 30.0, 44)]
    else:
        r = np.random.default_rng(year)
        names = list(r.permutation(TEAMS))
        if year == 2015:
            names.remove("Golden State Warriors")
            names.insert(0, "Golden State Warriors")
            acc_top = [("Golden State Warriors", .416, 73)]
            vol_top = [("Golden State Warriors", 31.6, 73)]
        else:
            acc_top, vol_top = [], []
        for i, n in enumerate(names):
            if len(acc_top) < 5 and n != "Golden State Warriors":
                acc_top.append((n, round(.40 - .005 * i, 3), int(r.integers(30, 65))))
        vol_names = list(r.permutation(TEAMS))
        for i, n in enumerate(vol_names):
            if len(vol_top) < 5 and n != "Golden State Warriors":
                vol_top.append((n, round(30 - .8 * i, 1), int(r.integers(30, 65))))
        acc_bot = [(n, round(.32 + .004 * i, 3), int(r.integers(20, 50))) for i, n in enumerate(r.permutation(TEAMS)[:5])]
        vol_bot = [(n, round(14 + .7 * i, 1), int(r.integers(20, 50))) for i, n in enumerate(r.permutation(TEAMS)[:5])]
    return {"acc_top": acc_top, "vol_top": vol_top, "acc_bot": acc_bot, "vol_bot": vol_bot}


def team_frame(rows: list, measure: str, percent: bool) -> pd.DataFrame:
    return pd.DataFrame({
        "Team": [r[0] for r in rows],
        measure: [f"{r[1]:.1%}" if percent else f"{r[1]:.1f}" for r in rows],
        "Games won": [r[2] for r in rows],
        "Games played": 82,
    })


def wins():
    banner()
    st.title("2. Whether three-point shooting wins")
    seasons = [y for y in YEARS if y != 2012]
    year = st.sidebar.selectbox("Season", seasons[::-1], format_func=label, index=0)
    i = YEARS.index(year)
    top_a, rest_a, bot_a = (win["accuracy"][g][year] for g in ("Top five", "All other teams", "Bottom five"))
    top_v, rest_v = win["attempts"]["Top five"][year], win["attempts"]["All other teams"][year]
    charts.headline(
        f"In {label(year)} the top five three-point teams by accuracy won {fmt(top_a, 'percent')} of "
        f"their games, the rest of the league {fmt(rest_a, 'percent')}.",
        f"Regular season only. Season selected: {label(year)}. Win share = games won / games played, "
        "pooled over the group.")
    charts.kpi_row(caption=f"Win share in {label(year)}, regular season; the last tile counts the regular season and playoffs.", tiles=[
        {"label": "Top five by accuracy", "value": top_a, "kind": "percent",
         "delta": top_a - rest_a, "versus": f"vs {fmt(rest_a, 'percent')} all other teams"},
        {"label": "Top five by attempts", "value": top_v, "kind": "percent",
         "delta": top_v - rest_v, "versus": f"vs {fmt(rest_v, 'percent')} all other teams"},
        {"label": "Bottom five by accuracy", "value": bot_a, "kind": "percent",
         "delta": bot_a - rest_a, "versus": f"vs {fmt(rest_a, 'percent')} all other teams"},
        {"label": "Team with more threes", "value": more3_win[year], "kind": "percent",
         "delta": more3_win[year] - .428, "versus": "vs 42.8% in 1985-86"},
    ])
    charts.headline("The best three-point shooters have won more than the rest, and the worst less",
                    "Win share by season: top five, all other teams and bottom five by three-point "
                    "accuracy. All other teams = every team outside the top five, the bottom five "
                    "included. Regular season. Questions 4 and 12. Does not follow the Season filter.")
    groups(win["accuracy"], "Top five")
    charts.headline("Teams that attempt the most threes win more, but those that attempt the "
                    "fewest do not win less",
                    "Win share by season: top five, all other teams and bottom five by three-point "
                    "attempts per game. All other teams = every team outside the top five, the "
                    "bottom five included. Regular season. Questions 5 and 12. Does not follow the Season filter.")
    groups(win["attempts"], "Top five")
    t = team_tables(year)
    charts.headline(f"The teams behind the {label(year)} figures",
                    f"Top five and bottom five by each measure, {label(year)}, regular season, with "
                    "the name each team used that season.")
    left, right = st.columns(2)
    with left:
        st.markdown("**Top five by accuracy**")
        st.dataframe(team_frame(t["acc_top"], "Accuracy", True), hide_index=True, width="stretch")
        st.markdown("**Bottom five by accuracy**")
        st.dataframe(team_frame(t["acc_bot"], "Accuracy", True), hide_index=True, width="stretch")
    with right:
        st.markdown("**Top five by attempts per game**")
        st.dataframe(team_frame(t["vol_top"], "Attempts per game", False), hide_index=True, width="stretch")
        st.markdown("**Bottom five by attempts per game**")
        st.dataframe(team_frame(t["vol_bot"], "Attempts per game", False), hide_index=True, width="stretch")
    charts.headline("The team that made more threes won 66.9% of games in 2022-23, up from 42.8% in 1985-86",
                    "Win share of the team with more threes made; games with equal threes left out. "
                    "Regular season and playoffs. Question 6. Does not follow the Season filter.")
    season_lines(more3_win, reference=(0.5, "50%: a coin flip"))


# ---------------------------------------------------------------------------
# 3. Whether games are more lopsided
# ---------------------------------------------------------------------------
def lopsided_page():
    banner()
    st.title("3. Whether games are more lopsided")
    charts.headline("Games won by 20+ points rose from 12.8% to 15.6%, and reach 25.1% "
                    "when one team makes 6 or more threes more than the other.",
                    "All 37 seasons, regular season and playoffs. 20+ points = a lopsided game.")
    charts.kpi_row(caption="The first two tiles are 2022-23 against 1985-86; the third is all seasons, games where one team made 6 or more threes than the other.", tiles=[
        {"label": "Average winning margin", "value": 11.2, "kind": "decimal", "delta": .4, "versus": "vs 10.8 in 1985-86"},
        {"label": "Games won by 20+", "value": .156, "kind": "percent", "delta": .028, "versus": "vs 12.8% in 1985-86"},
        {"label": "Out-made by 6+ threes", "value": .251, "kind": "percent", "delta": .133, "versus": "vs 11.8% at 0 to 2"},
    ])
    left, right = st.columns(2)
    with left:
        charts.headline("The average winning margin is 11.2 points, up from 10.8",
                        "Average of winner's points minus loser's points. Question 7.")
        season_lines(margin, kind="decimal")
    with right:
        charts.headline("15.6% of games are won by 20+ points, up from 12.8%",
                        "Share of games won by 20 points or more. Question 7.")
        season_lines(lopsided)
    charts.headline("Games where one team out-makes the other by 6+ threes are won by 20+ points 25.1% of the time",
                    "Share won by 20+ points, by the gap in threes made between the teams, all "
                    "44,909 games in scope. Question 8.")
    bands = pd.DataFrame({
        "Gap in threes made": ["6 or more (7,447 games, avg margin 13.8)",
                               "3 to 5 (14,702 games, avg margin 10.9)",
                               "0 to 2 (22,760 games, avg margin 10.4)"],
        "Share won by 20+": [.251, .142, .118]})
    charts.show(charts.ranked_bar(bands, "Gap in threes made", "Share won by 20+", kind="percent"))
    charts.headline("Top five three-point teams win by 20+ a little more often than the rest",
                    "Share of each group's wins that were by 20+ points. All other teams = every team "
                    "outside the top five. Regular season. Question 13.")
    left, right = st.columns(2)
    with left:
        st.markdown("**By accuracy**")
        groups(wins20["accuracy"], "Top five")
    with right:
        st.markdown("**By attempts per game**")
        groups(wins20["attempts"], "Top five")


# ---------------------------------------------------------------------------
# 4. Whether the playoffs differ
# ---------------------------------------------------------------------------
KNOWN_RANGES = {  # figures the spec gives for two ranges
    # AC-28: pooled three-point share of shots, 838 playoff and 11,979 regular-season games
    (2013, 2022): {"po_win": .674, "rs_win": .657, "po_lop": .200, "rs_lop": .160,
                   "po_share": .361, "rs_share": .339},
    (1985, 1994): {"po_win": .502, "rs_win": .516, "po_lop": .128, "rs_lop": .152},
}


def pooled(series: pd.Series, a: int, b: int):
    part = series[(series.index >= a) & (series.index <= b)].dropna()
    return None if part.empty else float(part.mean())


def playoffs():
    banner()
    st.title("4. Whether the playoffs differ")
    seasons = [y for y in YEARS if y != 2012]
    first = st.sidebar.selectbox("First season", seasons, format_func=label, index=seasons.index(2013))
    last = st.sidebar.selectbox("Last season", seasons, format_func=label, index=seasons.index(2022))
    if first > last:
        charts.nothing_to_show("a range that ends before it starts")
        return
    known = KNOWN_RANGES.get((first, last), {})
    po_w = known.get("po_win", pooled(po_win, first, last))
    rs_w = known.get("rs_win", pooled(more3_win, first, last))
    po_l = known.get("po_lop", pooled(po_lop, first, last))
    rs_l = known.get("rs_lop", pooled(lopsided, first, last))
    po_s = known.get("po_share", pooled(po_share, first, last))
    rs_s = known.get("rs_share", pooled(rs_share, first, last))
    span = label(first) if first == last else f"{label(first)} to {label(last)}"
    if po_w is None:
        charts.nothing_to_show(f"playoff games in {span}")
    else:
        charts.headline(
            f"Over {span} the team that made more threes won {fmt(po_w, 'percent')} of playoff games "
            f"and {fmt(rs_w, 'percent')} of regular-season games.",
            f"Pooled over every game in {span}. Playoffs compared with the regular season.")
        charts.kpi_row(caption=f"{span}, pooled over every game; playoffs against the regular season.", tiles=[
            {"label": "Playoff share of shots", "value": po_s, "kind": "percent",
             "delta": po_s - rs_s, "versus": f"vs {fmt(rs_s, 'percent')} regular season"},
            {"label": "Playoff win share", "value": po_w, "kind": "percent",
             "delta": po_w - rs_w, "versus": f"vs {fmt(rs_w, 'percent')} regular season"},
            {"label": "Playoff games won by 20+", "value": po_l, "kind": "percent",
             "delta": po_l - rs_l, "versus": f"vs {fmt(rs_l, 'percent')} regular season"},
        ])
    charts.headline("In the playoffs, threes are about the same share of shots as in the regular season",
                    "Share of shots that were threes, and three-point accuracy, by season, playoffs "
                    "and regular season. Seasons whose playoff games are missing from the data show as "
                    "gaps. Question 9. Does not follow the season range.")
    left, right = st.columns(2)
    with left:
        st.markdown("**Share of shots that were threes**")
        groups({"Playoffs": po_share, "Regular season": rs_share}, "Playoffs", playoffs=True)
    with right:
        st.markdown("**Three-point accuracy**")
        groups({"Playoffs": po_acc, "Regular season": rs_acc}, "Playoffs", playoffs=True)
    st.caption("Playoffs for 1995-96, inside the shorter-line band, are missing from the data.")
    if first <= 1995 <= last:
        st.caption("The season range above includes 1995-96, so its playoff figures leave that season out.")
    if po_w is None:
        return
    left, right = st.columns(2)
    with left:
        charts.headline(f"The team with more threes won {fmt(po_w, 'percent')} of playoff games",
                        f"Win share of the team that made more threes, {span}. Question 10.")
        df = pd.DataFrame({"Games": ["Playoffs", "Regular season"], "Win share": [po_w, rs_w]})
        charts.show(charts.ranked_bar(df, "Games", "Win share", kind="percent", highlight="Playoffs"))
    with right:
        charts.headline(f"{fmt(po_l, 'percent')} of playoff games were won by 20+ points",
                        f"Share of games won by 20 points or more, {span}. Question 11.")
        df = pd.DataFrame({"Games": ["Playoffs", "Regular season"], "Share won by 20+": [po_l, rs_l]})
        charts.show(charts.ranked_bar(df, "Games", "Share won by 20+", kind="percent", highlight="Playoffs"))


pages = [
    st.Page(cover, title="Cover", url_path="cover", default=True),
    st.Page(bottom_line, title="The bottom line", url_path="bottom-line"),
    st.Page(shift, title="1. How far the shift has gone", url_path="shift"),
    st.Page(wins, title="2. Whether three-point shooting wins", url_path="wins"),
    st.Page(lopsided_page, title="3. Whether games are more lopsided", url_path="lopsided"),
    st.Page(playoffs, title="4. Whether the playoffs differ", url_path="playoffs"),
]
PAGES = {page.url_path: page for page in pages}  # the cover links to these, so the menu and the links agree
st.navigation(pages).run()
