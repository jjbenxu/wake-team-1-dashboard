"""The Committee Evidence File look: deep navy, ember orange, hardwood tan.

Styling only. Every page calls one line at its top:

    theme.apply("shift", "Question 01 · Shift")

Ember orange is the one accent and always means "three-pointers" (it matches
ACCENT in dashboard/charts.py and primaryColor in .streamlit/config.toml).
Each page gets its own faint background tint; the accent never changes.
"""

import html

import streamlit as st

NAVY = "#0A1730"
CARD = "#14284A"
EMBER = "#FF7A1F"
TAN = "#D9BF93"
TEXT = "#E9EEF5"
MUTED = "#AEB9C9"

# Motion, kept light: the intro is under a second, the page fade is short.
INTRO_SECONDS = 0.9
FADE_SECONDS = 0.45

# A faint glow behind each page. Color here is decoration only.
TINTS = {
    "cover": "255,122,31",
    "bottom_line": "217,191,147",
    "shift": "70,130,220",
    "wins": "40,170,160",
    "lopsided": "150,110,220",
    "playoffs": "220,90,110",
}

_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800&family=Inter:wght@400;500;600&display=swap');
:root { --navy:__NAVY__; --card:__CARD__; --ember:__EMBER__; --tan:__TAN__; --text:__TEXT__; --muted:__MUTED__; }
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] { font-family: 'Inter', sans-serif; }
[data-testid="stApp"] {
  background-color: var(--navy);
  background-image:
    radial-gradient(900px 500px at 85% -10%, rgba(__TINT__,0.16), transparent 70%),
    repeating-linear-gradient(0deg, rgba(255,255,255,0.025) 0 1px, transparent 1px 96px),
    repeating-linear-gradient(90deg, rgba(255,255,255,0.025) 0 1px, transparent 1px 96px);
  background-attachment: fixed;
}
[data-testid="stHeader"] { background: transparent; }
h1, h2, h3, [data-testid="stHeading"] { font-family: 'Archivo', 'Inter', sans-serif !important; letter-spacing: -0.01em; }
h1 { font-weight: 800 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: var(--muted) !important; }
[data-testid="stMetric"], [data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {
  background: rgba(255,255,255,0.045);
  border: 1px solid rgba(255,255,255,0.11);
  border-radius: 14px;
  padding: 14px 16px;
  backdrop-filter: blur(8px);
  box-shadow: 0 6px 20px rgba(0,0,0,0.25);
  transition: transform .18s ease, border-color .18s ease;
}
/* Charts and tables are sized to their slot by Streamlit, so card padding on
   them pushes their right and bottom edges out of view (clipped end labels,
   overlapping tables). Charts get the same room inside the figure instead
   (charts.show); tables sit flush in their card. */
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"] { padding: 0; }
[data-testid="stMetric"]:hover, [data-testid="stPlotlyChart"]:hover, [data-testid="stDataFrame"]:hover {
  transform: translateY(-2px); border-color: rgba(217,191,147,0.45);
}
[data-testid="stMetricValue"] { font-family: 'Archivo', 'Inter', sans-serif; font-weight: 700; color: var(--text); }
[data-testid="stSidebar"] { background: rgba(10,23,48,0.92); border-right: 1px solid rgba(255,255,255,0.08); }
[data-testid="stSidebarNav"] a, [data-testid="stSidebarNavLink"], [data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {
  border-radius: 999px !important; padding: 6px 14px !important; margin: 3px 0;
  border: 1px solid rgba(255,255,255,0.14); background: rgba(255,255,255,0.04);
}
[data-testid="stSidebarNav"] a:hover, [data-testid="stSidebarNavLink"]:hover { border-color: var(--ember); }
[data-testid="stSidebarNav"] a[aria-current="page"], [data-testid="stSidebarNavLink"][aria-current="page"] {
  background: rgba(255,122,31,0.18) !important; border-color: var(--ember); font-weight: 600;
}
.eyebrow {
  display: inline-block; margin: 0 0 6px; padding: 3px 12px; border-radius: 999px;
  background: rgba(255,122,31,0.16); border: 1px solid var(--ember); color: var(--ember);
  font: 600 0.78rem 'Inter', sans-serif; letter-spacing: 0.08em; text-transform: uppercase;
}
[data-testid="stPageLink-NavLink"] {
  border-radius: 999px !important; padding: 6px 14px !important;
  border: 1px solid rgba(255,255,255,0.18); background: rgba(255,255,255,0.05);
}
[data-testid="stPageLink-NavLink"]:hover { border-color: var(--ember); background: rgba(255,122,31,0.12); }
[data-testid="stPageLink-NavLink"] p { color: var(--text); font-weight: 500; }
.scope-note {
  margin: 8px 0 14px; padding: 10px 14px; border-radius: 10px; color: var(--tan);
  background: rgba(217,191,147,0.09); border: 1px solid rgba(217,191,147,0.35);
  border-left: 4px solid var(--ember); font-size: 0.95rem;
}
[class*="st-key-card-"] {
  background: rgba(255,255,255,0.045); border: 1px solid rgba(255,255,255,0.11);
  border-radius: 14px; padding: 16px 18px; backdrop-filter: blur(8px);
  box-shadow: 0 6px 20px rgba(0,0,0,0.25); transition: transform .18s ease, border-color .18s ease;
}
[data-testid="stColumn"]:has([class*="st-key-card-claim"]) > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] { flex: 1 1 auto; }
[class*="st-key-card-claim"] { flex: 1 1 auto; }
[class*="st-key-card-"]:hover { transform: translateY(-2px); border-color: rgba(217,191,147,0.45); }
.claim-name { color: var(--tan); font: 600 0.82rem 'Inter', sans-serif; letter-spacing: 0.04em; text-transform: uppercase; min-height: 2.6em; }
.claim-figure { color: var(--ember); font: 800 2.8rem 'Archivo', 'Inter', sans-serif; line-height: 1.1; margin: 4px 0 6px; }
@keyframes fade-__PAGE__ { from { opacity: 0; } to { opacity: 1; } }
[data-testid="stMainBlockContainer"] { animation: fade-__PAGE__ __FADE__s ease-out both; }
.intro-overlay { position: fixed; inset: 0; z-index: 99999; display: grid; place-items: center; background: var(--navy); pointer-events: none; animation: intro-out __INTRO__s ease-in forwards; }
.intro-ball { position: relative; width: 84px; height: 84px; border-radius: 50%; overflow: hidden; background: radial-gradient(circle at 35% 30%, #FFA55C, #FF7A1F 55%, #C4540C); box-shadow: 0 10px 30px rgba(255,122,31,0.35); animation: intro-drop __BALL__s cubic-bezier(.3,.7,.4,1) both; }
.intro-ball::before { content: ""; position: absolute; left: 50%; top: 0; bottom: 0; width: 3px; margin-left: -1.5px; background: #5A2406; opacity: 0.7; }
.intro-ball::after { content: ""; position: absolute; top: 50%; left: 0; right: 0; height: 3px; margin-top: -1.5px; background: #5A2406; opacity: 0.7; }
@keyframes intro-drop { 0% { transform: translateY(-38vh); } 60% { transform: translateY(0); } 78% { transform: translateY(-12vh); } 100% { transform: translateY(0); } }
@keyframes intro-out { 0%, 70% { opacity: 1; visibility: visible; } 100% { opacity: 0; visibility: hidden; } }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } .intro-overlay { display: none !important; } }
"""


def _flat(css: str) -> str:
    """One line, so Markdown cannot read indented or blank lines as code."""
    return " ".join(css.split())


def _fill(css: str, tint: str, page: str = "") -> str:
    for key, value in {"NAVY": NAVY, "CARD": CARD, "EMBER": EMBER, "TAN": TAN, "TEXT": TEXT,
                       "MUTED": MUTED, "TINT": tint,
                       "PAGE": page.replace("_", "-"), "FADE": str(FADE_SECONDS),
                       "INTRO": str(INTRO_SECONDS), "BALL": f"{INTRO_SECONDS * 0.7:.2f}"}.items():
        css = css.replace(f"__{key}__", value)
    return css


# Where the motion rules start in _CSS; everything before it is the fixed look.
_MOTION_STARTS = "@keyframes fade-__PAGE__"
# The base look has no page tint: the glow is drawn in the navy it sits on.
_NO_TINT = "10,23,48"


def base() -> None:
    """The fixed look (fonts, colors, cards, sidebar), drawn once by streamlit_app.py.

    Streamlit clears a page's own elements the moment the viewer picks another
    page, and each page's style block goes with them, so for a moment the app
    fell back to Streamlit's default look and then snapped back. Elements drawn
    by the entry script are kept across page switches, so this copy holds the
    look steady while the next page loads. It is the same on every page and has
    no animation; each page still adds its tint and fade with apply().
    """
    fixed = _CSS.split(_MOTION_STARTS)[0]
    st.html(f"<style>{_flat(_fill(fixed, _NO_TINT))}</style>")


def apply(page: str, eyebrow: str = "") -> None:
    """Style this page. `page` picks the background tint; `eyebrow` is the small section pill.

    The first call in a visit also plays the short basketball intro (once per
    session; a later page or filter change does not repeat it).
    """
    css = _fill(_CSS, TINTS.get(page, TINTS["cover"]), page)
    pill = f'<div class="eyebrow">{html.escape(eyebrow)}</div>' if eyebrow else ""
    intro = ""
    if not st.session_state.get("intro_played"):
        st.session_state["intro_played"] = True
        intro = '<div class="intro-overlay"><div class="intro-ball"></div></div>'
    st.html(f"<style>{_flat(css)}</style>{intro}{pill}")
