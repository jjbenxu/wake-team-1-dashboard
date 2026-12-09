"""The dashboard's page menu. Run it with:  streamlit run streamlit_app.py

Each screen design.md draws is one file in views/, listed below in menu
order. Keep every query in dashboard/metrics.py and draw every chart with
dashboard/charts.py.

Rule for a public app on a shared login: no box where a viewer can type SQL.
Filters (dropdowns, sliders, dates) pass values to the queries as parameters.
"""

from pathlib import Path

import streamlit as st

from dashboard import db, metrics, theme

st.set_page_config(page_title="Courtside: the three-point line", layout="wide")

# The fixed look, drawn here so it stays in place while the viewer moves
# between pages (see theme.base).
theme.base()

# Page files are found from this file's folder, so the app starts the same
# from any working directory.
VIEWS = Path(__file__).parent / "views"


# Cached for ten minutes: every viewer shares one answer instead of each
# sending the same query to the server.
@st.cache_data(ttl=600)
def load_about():
    return metrics.about(db.get_engine())


# Connect before drawing any page: a missing or placeholder password stops
# here with a message saying what to fix.
about = load_about()

pages = [
    st.Page(VIEWS / "cover.py", title="Cover", url_path="cover", default=True),
    st.Page(VIEWS / "bottom_line.py", title="The bottom line", url_path="bottom-line"),
    st.Page(VIEWS / "shift.py", title="1. How far the shift has gone", url_path="shift"),
    st.Page(VIEWS / "wins.py", title="2. Whether three-point shooting wins", url_path="wins"),
    st.Page(VIEWS / "lopsided.py", title="3. Whether games are more lopsided", url_path="lopsided"),
    st.Page(VIEWS / "playoffs.py", title="4. Whether the playoffs differ", url_path="playoffs"),
]
st.navigation(pages).run()
