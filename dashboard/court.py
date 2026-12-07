"""The cover's half-court drawing (Make it yours). An illustration only.

Solid = the current three-point line (23.75 ft arc, 22 ft in the corners).
Dashed = a deeper line, drawn only to show the idea; it is not a measured
distance. The data records whether a shot was a three, not how far out.
Half court at 10 units to the foot: baseline at the bottom, basket 5.25 ft out.
"""

CURRENT = "#FF7A1F"   # ember: the three-point line
PROPOSED = "#D9BF93"  # hardwood tan
COURT = "#AEB9C9"

HALF_COURT = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 470" width="500" height="470">
<title>Half court: current three-point line (solid) and a deeper proposed line (dashed). Illustrative, not to scale.</title>
<rect x="1" y="1" width="498" height="468" fill="none" stroke="{COURT}" stroke-opacity="0.55" stroke-width="2"/>
<rect x="170" y="280" width="160" height="190" fill="none" stroke="{COURT}" stroke-opacity="0.55" stroke-width="2"/>
<path d="M190 280 A60 60 0 0 1 310 280" fill="none" stroke="{COURT}" stroke-opacity="0.55" stroke-width="2"/>
<line x1="220" y1="430" x2="280" y2="430" stroke="{COURT}" stroke-opacity="0.8" stroke-width="3"/>
<circle cx="250" cy="417.5" r="8" fill="none" stroke="{COURT}" stroke-opacity="0.8" stroke-width="2.5"/>
<path d="M30 328 L30 270 A265 265 0 0 1 470 270 L470 328" fill="none" stroke="{PROPOSED}" stroke-width="4" stroke-dasharray="12 9" stroke-linecap="round"/>
<path d="M30 470 L30 328 A237.5 237.5 0 0 1 470 328 L470 470" fill="none" stroke="{CURRENT}" stroke-width="4.5" stroke-linecap="round"/>
</svg>"""

LEGEND = (
    '<div style="display:flex;flex-wrap:wrap;gap:6px 22px;margin-top:4px;font-size:0.9rem;color:#E9EEF5">'
    f'<span><span style="display:inline-block;width:30px;border-top:4px solid {CURRENT};vertical-align:middle;margin-right:8px"></span>Current three-point line</span>'
    f'<span><span style="display:inline-block;width:30px;border-top:4px dashed {PROPOSED};vertical-align:middle;margin-right:8px"></span>Proposed deeper line</span>'
    '</div>'
    '<div style="margin-top:6px;font-size:0.8rem;color:#AEB9C9">Illustrative, not to scale. The data does not record shot distance.</div>'
)
