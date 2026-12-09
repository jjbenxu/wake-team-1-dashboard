"""The cover: the first screen in the menu (Make it yours; design.md "Cover").

The database's name, the scope note, the three claims behind the proposal
with one key figure each, links to every section, the half-court drawing, and
the stakeholder brief word for word (read from briefs/).

Every figure on a claim card is the same one its section shows, from the same
dashboard/metrics.py functions. Nothing new is queried. The half-court drawing
is an illustration (see dashboard/court.py).
"""

from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit.errors import StreamlitPageNotFoundError

from dashboard import charts, court, db, metrics, theme
from dashboard.seasons import season_label

ROOT = Path(__file__).resolve().parent.parent
BRIEF = (ROOT / "briefs" / "stakeholder-email.md").read_text(encoding="utf-8").strip()
FIRST, NOW = 1985, 2022   # 1985-86 and 2022-23, as in the sections

SECTIONS = [
    ("views/bottom_line.py", "The bottom line"),
    ("views/shift.py", "1 · Shift"),
    ("views/wins.py", "2 · Winning"),
    ("views/lopsided.py", "3 · Lopsided games"),
    ("views/playoffs.py", "4 · Playoffs"),
]


# Cached for ten minutes: every viewer shares one answer. The same functions
# sections 1, 2 and 3 call.
@st.cache_data(ttl=600)
def load_share_of_shots() -> pd.DataFrame:
    return metrics.league_share_of_shots(db.get_engine())


@st.cache_data(ttl=600)
def load_groups() -> pd.DataFrame:
    return metrics.win_share_by_group(db.get_engine())


@st.cache_data(ttl=600)
def load_margins() -> pd.DataFrame:
    return metrics.margins_by_season(db.get_engine())


def pct(value: float) -> str:
    return charts.fmt(value, "percent")


def to_section(path: str, label: str) -> None:
    try:
        st.page_link(path, label=label)
    except StreamlitPageNotFoundError:
        st.write(label)  # only when this file is run on its own, outside the menu


def claim(key: str, name: str, figure: str, detail: str, path: str, note: str = "") -> None:
    """One claim card: the claim from the brief, its key figure, what it measures, a link."""
    with st.container(key=f"card-claim-{key}"):
        st.html(f'<div class="claim-name">{name}</div><div class="claim-figure">{figure}</div>')
        st.markdown(detail)
        if note:
            st.caption(note)
        to_section(path, "See the evidence →")


# ---- the figures (the same ones sections 1, 2 and 3 show) --------------------

shots = load_share_of_shots().set_index("season")["value"]
groups = load_groups()
accuracy_now = groups[(groups["measure"] == "accuracy") & (groups["season"] == NOW)].set_index("team_group")["value"]
attempts_now = groups[(groups["measure"] == "attempts") & (groups["season"] == NOW)].set_index("team_group")["value"]
lopsided = load_margins().set_index("season")["lopsided_share"]
then, now = season_label(FIRST), season_label(NOW)

# ---- the page ------------------------------------------------------------------

theme.apply("cover", "Committee Evidence File")

left, right = st.columns([3, 2], gap="large")

with left:
    st.title("Should the three-point line move back?")
    st.subheader("The verdict comes from the data.")
    st.markdown("Courtside Basketball · Prepared for Aubrey Lamar · Rules review, June 18")
    st.markdown("**Database: courtside**")
    st.html('<div class="scope-note">Regular season and playoff games only, 1985-86 to 2022-23. '
            'Preseason and All-Star games excluded.</div>')

with right:
    with st.container(key="card-court"):
        st.image(court.HALF_COURT, width="stretch")
        st.html(court.LEGEND)

st.caption("Go to a section")
for column, (path, label) in zip(st.columns(len(SECTIONS)), SECTIONS):
    with column:
        to_section(path, label)

st.subheader("The three claims behind the proposal")
one, two, three = st.columns(3)
with one:
    claim("shift", "Claim 1 · The modern game is over-reliant on the long-range shot",
          pct(shots[NOW]),
          f"of all shots were three-pointers in {now}, up from {pct(shots[FIRST])} in {then}.",
          "views/shift.py")
with two:
    claim("wins", "Claim 2 · Clubs cannot succeed without it",
          pct(accuracy_now["top"]),
          f"of games won by the top five teams by three-point accuracy in {now}. "
          f"The bottom five won {pct(accuracy_now['bottom'])}; "
          f"the bottom five by attempts per game won {pct(attempts_now['bottom'])}.",
          "views/wins.py")
with three:
    claim("lopsided", "Claim 3 · Too many games are decided early",
          pct(lopsided[NOW]),
          f"of games were won by 20+ points in {now}, up from {pct(lopsided[FIRST])} in {then}.",
          "views/lopsided.py",
          "Measured by final margin; the data does not show when a game was decided.")

st.subheader("The stakeholder brief")
with st.container(key="card-brief"):
    st.markdown(BRIEF, unsafe_allow_html=True)
