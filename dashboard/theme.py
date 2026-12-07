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
[class*="st-key-card-claim"] { height: 100%; }
[class*="st-key-card-"]:hover { transform: translateY(-2px); border-color: rgba(217,191,147,0.45); }
.claim-name { color: var(--tan); font: 600 0.82rem 'Inter', sans-serif; letter-spacing: 0.04em; text-transform: uppercase; min-height: 2.6em; }
.claim-figure { color: var(--ember); font: 800 2.8rem 'Archivo', 'Inter', sans-serif; line-height: 1.1; margin: 4px 0 6px; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
"""


def _flat(css: str) -> str:
    """One line, so Markdown cannot read indented or blank lines as code."""
    return " ".join(css.split())


def apply(page: str, eyebrow: str = "") -> None:
    """Style this page. `page` picks the background tint; `eyebrow` is the small section pill."""
    css = _CSS
    for key, value in {"NAVY": NAVY, "CARD": CARD, "EMBER": EMBER, "TAN": TAN, "TEXT": TEXT,
                       "MUTED": MUTED, "TINT": TINTS.get(page, TINTS["cover"])}.items():
        css = css.replace(f"__{key}__", value)
    pill = f'<div class="eyebrow">{html.escape(eyebrow)}</div>' if eyebrow else ""
    st.html(f"<style>{_flat(css)}</style>{pill}")
