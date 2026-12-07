"""The cover: the first screen in the menu (Make it yours; design.md "Cover").

The database's name, the scope note, links to every section, the stakeholder
brief word for word (read from briefs/), and a half-court drawing: the current
three-point line solid, a deeper line dashed. The drawing is an illustration
only. The data records whether a shot was a three, not its distance, so how
far the line would move is not something the dashboard can show.
"""

from pathlib import Path

import streamlit as st
from streamlit.errors import StreamlitPageNotFoundError

from dashboard import theme

ROOT = Path(__file__).resolve().parent.parent
BRIEF = (ROOT / "briefs" / "stakeholder-email.md").read_text(encoding="utf-8").strip()

SECTIONS = [
    ("views/bottom_line.py", "The bottom line"),
    ("views/shift.py", "1 · Shift"),
    ("views/wins.py", "2 · Winning"),
    ("views/lopsided.py", "3 · Lopsided games"),
    ("views/playoffs.py", "4 · Playoffs"),
]

# Half court, 10 units to the foot: baseline at the bottom, basket 5.25 ft out.
# Solid = the current line (23.75 ft arc, 22 ft in the corners). Dashed = a
# deeper line, drawn only to show the idea; it is not a measured distance.
HALF_COURT = """
<svg viewBox="0 0 500 470" role="img" aria-label="Half court. The current three-point line is solid; a deeper proposed line is dashed. Illustrative, not to scale." style="width:100%;height:auto;display:block">
  <rect x="1" y="1" width="498" height="468" fill="none" stroke="#AEB9C9" stroke-opacity="0.55" stroke-width="2"/>
  <rect x="170" y="280" width="160" height="190" fill="none" stroke="#AEB9C9" stroke-opacity="0.55" stroke-width="2"/>
  <path d="M190 280 A60 60 0 0 1 310 280" fill="none" stroke="#AEB9C9" stroke-opacity="0.55" stroke-width="2"/>
  <line x1="220" y1="430" x2="280" y2="430" stroke="#AEB9C9" stroke-opacity="0.8" stroke-width="3"/>
  <circle cx="250" cy="417.5" r="8" fill="none" stroke="#AEB9C9" stroke-opacity="0.8" stroke-width="2.5"/>
  <path d="M30 328 L30 270 A265 265 0 0 1 470 270 L470 328" fill="none" stroke="#D9BF93" stroke-width="4" stroke-dasharray="12 9" stroke-linecap="round"/>
  <path d="M30 470 L30 328 A237.5 237.5 0 0 1 470 328 L470 470" fill="none" stroke="#FF7A1F" stroke-width="4.5" stroke-linecap="round"/>
</svg>
"""

LEGEND = """
<div style="display:flex;flex-wrap:wrap;gap:6px 22px;margin-top:12px;font-size:0.9rem;color:#E9EEF5">
  <span><span style="display:inline-block;width:30px;border-top:4px solid #FF7A1F;vertical-align:middle;margin-right:8px"></span>Current three-point line</span>
  <span><span style="display:inline-block;width:30px;border-top:4px dashed #D9BF93;vertical-align:middle;margin-right:8px"></span>Proposed deeper line</span>
</div>
<div style="margin-top:6px;font-size:0.8rem;color:#AEB9C9">Illustrative, not to scale. The data does not record shot distance.</div>
"""


def _flat(markup: str) -> str:
    return " ".join(markup.split())


theme.apply("cover", "Committee Evidence File")

left, right = st.columns([3, 2], gap="large")

with left:
    st.title("Should the three-point line move back?")
    st.subheader("The verdict comes from the data.")
    st.markdown("Courtside Basketball · Prepared for Aubrey Lamar · Rules review, June 18")
    st.markdown("**Database: courtside**")
    st.info("Regular season and playoff games only, 1985-86 to 2022-23. "
            "Preseason and All-Star games excluded.")
    st.caption("Go to a section")
    for column, (path, label) in zip(st.columns(len(SECTIONS)), SECTIONS):
        with column:
            try:
                st.page_link(path, label=label)
            except StreamlitPageNotFoundError:
                st.write(label)  # only when this file is run on its own, outside the menu

with right:
    st.html(_flat(HALF_COURT) + _flat(LEGEND))

st.subheader("The stakeholder brief")
with st.container(border=True):
    st.markdown(BRIEF, unsafe_allow_html=True)
