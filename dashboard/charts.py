"""Every headline, number tile, and chart on the dashboard, in one house style.

design.md states the style rules in words; this module is where they live in
code. Views call these helpers instead of drawing charts directly, so a view
built by any teammate, in any session, looks like the rest of the dashboard.
To change the look, change the rule in design.md and the matching line here
(and the theme in .streamlit/config.toml), never one view at a time.
In Make it yours the look is the team's to change: change it here and in
design.md in the same commit.

Number kinds: "money" ($1,234, or $5.65 under $10), "count" (1,234),
"percent" (12.3%, from a fraction such as 0.123), "decimal" (34.2, one
decimal, for averages such as attempts per game or points of margin).
"""

import re

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# The accent marks what the headline is about; everything else is neutral.
# Red is kept for a loss or a miss. The accent matches primaryColor in
# .streamlit/config.toml.
ACCENT = "#FF7A1F"    # ember orange: three-pointers, on every chart
NEUTRAL = "#B4BAC1"
NEGATIVE = "#FF6B6B"
TEXT = "#E9EEF5"
TAN = "#D9BF93"       # hardwood tan: highlights
MUTED = "#AEB9C9"     # small gray text on cards
GRID = "rgba(255,255,255,0.10)"

# One height for every season-by-season line chart, so about two fit on a laptop screen.
LINE_CHART_HEIGHT = 300

# Room between a chart card's border and the figure (see show).
CARD_PAD_X, CARD_PAD_Y = 16, 14

# d3 formats for chart labels, Python formats for headline numbers. Money
# under $10 keeps its cents: a $5.65 average order must not read as $6.
_D3 = {"money": "$,.0f", "count": ",.0f", "percent": ".1%", "cents": "$,.2f", "decimal": ",.1f"}
_PY = {"money": "${:,.0f}", "count": "{:,.0f}", "percent": "{:.1%}", "cents": "${:,.2f}", "decimal": "{:,.1f}"}


def _kind(kind: str, largest: float) -> str:
    return "cents" if kind == "money" and abs(largest) < 10 else kind


def fmt(value, kind: str) -> str:
    """One number written the house way, for headlines and captions."""
    return _PY[_kind(kind, float(value))].format(float(value))


def headline(takeaway: str, note: str = "") -> None:
    """A section's headline: the takeaway as a sentence, then what it measures.

    takeaway: the answer, with its number ("The South earns 35% of sales").
    note: the metric, its period, and its filters, from the spec.
    """
    st.subheader(takeaway)
    if note:
        st.caption(note)


# Tile text: Streamlit cuts long text off with "..."; this lets it wrap at
# spaces instead. The change under the number is plain small gray text (no
# pill), and `lines` reserves the same label height in every tile so the big
# numbers sit on one line.
def _tile_style(lines: int) -> str:
    return f"""<style>
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] *,
[data-testid="stMetricDelta"], [data-testid="stMetricDelta"] * {{
  white-space: normal !important; overflow: visible !important;
  text-overflow: clip !important; overflow-wrap: normal !important;
  word-break: normal !important;
}}
[data-testid="stMetricLabel"] {{ min-height: {1.6 * lines:.1f}em; }}
[data-testid="stMetricDelta"] {{
  background: transparent !important; padding: 0 !important;
  color: #AEB9C9 !important; font-size: 0.85rem !important;
  height: auto !important; line-height: 1.35 !important;
}}
[data-testid="stMetricDelta"] * {{ color: #AEB9C9 !important; }}
</style>"""


def _no_break(text: str) -> str:
    """Keep a season such as 1985-86 on one line (a non-breaking hyphen)."""
    return re.sub(r"(\d{4})-(\d{2})", lambda m: f"{m[1]}‑{m[2]}", text)


def kpi_row(tiles: list[dict], caption: str = "") -> None:
    """A row of headline numbers, each against a comparison.

    Each tile is {"label", "value", "kind"} plus, optionally, "delta" (the
    change against the comparison, same kind, written to the same precision
    as the value) and "versus" (what it is compared with, such as "vs last
    year").

    caption: one line above the row for what every tile shares, such as the
    season, so labels stay short (about 24 characters).

    A tile states a difference, not a verdict: the change is plain small gray
    text under the number, with no arrow or pill (never green or red). Seasons
    in it use a non-breaking hyphen, so "1985-86" stays on one line.
    """
    longest = max(len(tile["label"]) for tile in tiles)
    st.html(_tile_style(1 if longest <= 24 else 2))
    if caption:
        st.caption(caption)
    for column, tile in zip(st.columns(len(tiles)), tiles):
        delta = None
        if tile.get("delta") is not None:
            sign = "+" if float(tile["delta"]) >= 0 else "-"
            precision = _kind(tile["kind"], float(tile["value"]))
            if tile["kind"] == "percent":  # a gap between two percentages is in points
                delta = sign + f"{abs(float(tile['delta'])) * 100:.1f} pts"
            else:
                delta = sign + _PY[precision].format(abs(float(tile["delta"])))
            if tile.get("versus"):
                delta += _no_break(f" {tile['versus']}")
        column.metric(
            tile["label"], fmt(tile["value"], tile["kind"]), delta,
            delta_color="off", delta_arrow="off",
        )


def ranked_bar(
    df: pd.DataFrame,
    label: str,
    value: str,
    kind: str = "money",
    highlight: str | None = None,
    top: int = 10,
) -> go.Figure:
    """Items ranked by size: horizontal bars, largest at the top.

    The highlighted item (the largest, unless named) gets the accent color;
    the rest stay neutral. Each bar carries its value, so the chart needs no
    axis numbers or gridlines.
    """
    data = df.nlargest(top, value)
    focus = highlight if highlight is not None else data.iloc[0][label]
    colors = [ACCENT if item == focus else NEUTRAL for item in data[label]]
    d3 = _D3[_kind(kind, data[value].abs().max())]
    fig = px.bar(data, x=value, y=label, orientation="h")
    fig.update_traces(
        marker_color=colors,
        texttemplate=f"%{{x:{d3}}}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=f"%{{y}}: %{{x:{d3}}}<extra></extra>",
    )
    fig.update_yaxes(categoryorder="total ascending", title=None)
    fig.update_xaxes(visible=False, rangemode="tozero")
    return _house(fig, height=max(240, 34 * len(data) + 60))


def _mark(fig: go.Figure, shade: tuple | None, missing: list | None,
          note: str | None = None) -> None:
    """Optional marks on a time axis: a light labeled band, and missing periods.

    shade: (start, end, label), a band across that stretch of the x axis.
    missing: x values with no data; each is flagged "Missing from the data".
    note: with several missing periods, one line of text below the axis that
    names them (each period then gets only a dotted line, so labels never collide).
    """
    if shade:
        start, end, label = shade
        fig.add_vrect(x0=start, x1=end, fillcolor=NEUTRAL, opacity=0.2,
                      line_width=0, layer="below")
        # The label sits above the plot area, so it never covers a line.
        fig.add_annotation(
            x=start, y=1, xref="x", yref="paper", text=label, showarrow=False,
            xanchor="left", yanchor="bottom", font={"size": 12, "color": TEXT},
        )
    for x in missing or []:
        fig.add_vline(x=x, line_dash="dot", line_color=NEUTRAL, line_width=1)
        if note is None:
            # The note sits below the axis labels, clear of them and of the lines.
            fig.add_annotation(
                x=x, y=0, xref="x", yref="paper", text="Missing from the data",
                showarrow=False, xanchor="center", yanchor="top", yshift=-30,
                font={"size": 11, "color": TEXT},
            )
    if note and missing:
        fig.add_annotation(
            x=0, y=0, xref="paper", yref="paper", text=note, showarrow=False,
            xanchor="left", yanchor="top", yshift=-30, align="left",
            font={"size": 11, "color": TEXT},
        )


# Closest two end labels may sit, as a share of the height the lines cover.
MIN_LABEL_GAP = 0.07


def spread_labels(ys: list[float], span: float, gap: float = MIN_LABEL_GAP) -> list[float]:
    """Heights for end labels, nudged apart so no two overlap.

    ys: where each line ends. span: the height the lines cover on the chart.
    The labels keep their top-to-bottom order; where two sit closer than
    `gap` of the span, the pair is moved apart evenly about its middle.
    """
    if len(ys) < 2 or span <= 0:
        return list(ys)
    need = gap * span
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    placed = [ys[i] for i in order]
    for _ in range(len(placed) * 4):
        moved = False
        for k in range(len(placed) - 1):
            short = need - (placed[k + 1] - placed[k])
            if short > 1e-12:
                placed[k] -= short / 2
                placed[k + 1] += short / 2
                moved = True
        if not moved:
            break
    out = list(ys)
    for pos, i in enumerate(order):
        out[i] = placed[pos]
    return out


def _label_axis(fig: go.Figure, xs, tick_label, every: int = 10) -> None:
    """A time axis that ends where the data ends and names each period.

    tick_label: a function from an x value to the text shown for it, such as
    1999 -> "1999-00". The axis runs from the first to the last x value and no
    further, with a named tick every few periods, and hover shows the name.
    """
    if tick_label is None:
        return
    values = sorted(set(xs))
    ticks = [x for x in values if (x - values[0]) % every == 0]
    fig.update_xaxes(
        range=[values[0] - 0.5, values[-1] + 0.5], autorange=False,
        tickmode="array", tickvals=ticks, ticktext=[tick_label(x) for x in ticks],
    )
    for trace in fig.data:
        trace.customdata = [tick_label(x) for x in trace.x]
        trace.hovertemplate = trace.hovertemplate.replace("%{x}", "%{customdata}")


def trend_line(
    df: pd.DataFrame, date: str, value: str, kind: str = "money",
    shade: tuple | None = None, missing: list | None = None,
    reference: tuple | None = None, tick_label=None,
) -> go.Figure:
    """Change over time: one line in the accent color, the latest value labeled.

    shade and missing: see _mark. A missing period is a gap in the line.
    reference: (y, label), a thin gray line across the chart with a direct
    label, such as (0.5, "50%: a coin flip").
    tick_label: see _label_axis; use it when x is a season's start year.
    """
    data = df.sort_values(date)
    d3 = _D3[_kind(kind, data[value].abs().max())]
    fig = px.line(data, x=date, y=value)
    fig.update_traces(
        line={"color": ACCENT, "width": 3},
        hovertemplate=f"%{{x}}: %{{y:{d3}}}<extra></extra>",
    )
    last = data.iloc[-1]
    fig.add_annotation(
        x=last[date], y=last[value], text=fmt(last[value], kind),
        showarrow=False, xanchor="left", xshift=8, font={"color": ACCENT, "size": 14},
    )
    fig.update_traces(connectgaps=False)
    fig.update_xaxes(title=None, showgrid=False)
    fig.update_yaxes(title=None, tickformat=d3, gridcolor=GRID)
    _mark(fig, shade, missing)
    top = 34 if shade else 10
    if reference:
        level, text = reference
        fig.add_hline(
            y=level, line_color=NEUTRAL, line_width=1, annotation_text=text,
            annotation_position="bottom right",
            annotation_font={"size": 12, "color": TEXT},
        )
    fig = _house(fig, height=LINE_CHART_HEIGHT)
    fig.update_layout(margin={"t": top, "b": 52 if missing else 0})
    _label_axis(fig, data[date], tick_label)
    return fig


# Dot size for a period that stands alone between gaps (see compare_lines).
ALONE_DOT = 8


def _alone_sizes(values: pd.Series) -> list[int]:
    """One marker size per point: ALONE_DOT where a value has no value on
    either side of it (so no line segment reaches it), 0 everywhere else."""
    has = values.notna().tolist()
    sizes = []
    for i, present in enumerate(has):
        left = i > 0 and has[i - 1]
        right = i < len(has) - 1 and has[i + 1]
        sizes.append(ALONE_DOT if present and not left and not right else 0)
    return sizes


def compare_lines(
    df: pd.DataFrame, date: str, value: str, group: str, kind: str = "percent",
    highlight: str | None = None, shade: tuple | None = None,
    missing: list | None = None, tick_label=None, missing_note: str | None = None,
) -> go.Figure:
    """Two or three groups over time: the highlighted group in the accent
    color, the others in neutral gray, every line labeled at its right end
    with its name and latest value (so color never carries meaning alone).

    group: the column that names each line. highlight: the group the headline
    is about (the first group, unless named). shade and missing: see _mark.
    tick_label: see _label_axis; use it when x is a season's start year.
    missing_note: see _mark, note.
    """
    data = df.sort_values(date)
    focus = highlight if highlight is not None else data.iloc[0][group]
    d3 = _D3[_kind(kind, data[value].abs().max())]
    fig = go.Figure()
    grays = ["#9AA6B6", NEUTRAL]
    ends = []  # (name, is the highlighted line, last x, last value)
    for name, part in data.groupby(group, sort=False):
        is_focus = name == focus
        color = ACCENT if is_focus else grays[len(fig.data) % 2]
        fig.add_trace(go.Scatter(
            x=part[date], y=part[value], mode="lines+markers", name=name,
            line={"color": color, "width": 3 if is_focus else 2},
            # A dot only where a period stands alone between two gaps: a line
            # needs two neighbors, so without it that period would not show.
            marker={"color": color, "size": _alone_sizes(part[value])},
            connectgaps=False,
            hovertemplate=f"{name} %{{x}}: %{{y:{d3}}}<extra></extra>",
        ))
        last = part.dropna(subset=[value]).iloc[-1]
        ends.append((name, is_focus, last[date], last[value]))
    # Each line is named at its right end; close ends are nudged apart.
    span = float(data[value].max() - data[value].min())
    heights = spread_labels([e[3] for e in ends], span)
    for (name, is_focus, x, y), height in zip(ends, heights):
        fig.add_annotation(
            x=x, y=height, text=f"{name} {fmt(y, kind)}",
            showarrow=False, xanchor="left", xshift=8,
            font={"color": ACCENT if is_focus else TEXT, "size": 13},
        )
    fig.update_xaxes(title=None, showgrid=False)
    fig.update_yaxes(title=None, tickformat=d3, gridcolor=GRID)
    _mark(fig, shade, missing, missing_note)
    fig = _house(fig, height=LINE_CHART_HEIGHT)
    fig.update_layout(margin={"l": 0, "r": 190, "t": 34 if shade else 10,
                              "b": (78 if missing_note else 52) if missing else 0})
    _label_axis(fig, data[date], tick_label)
    return fig


def show(fig: go.Figure) -> None:
    """Put a chart on the page, full width, without the toolbar.

    The chart sits in a card (theme.py). The card's inner room is added here,
    inside the figure, and the figure is made taller by the same amount, so the
    plot keeps its size and no end label or below-axis note is cut off.
    """
    margin = fig.layout.margin
    fig.update_layout(
        height=(fig.layout.height or LINE_CHART_HEIGHT) + 2 * CARD_PAD_Y,
        margin={"l": (margin.l or 0) + CARD_PAD_X, "r": (margin.r or 0) + CARD_PAD_X,
                "t": (margin.t or 0) + CARD_PAD_Y, "b": (margin.b or 0) + CARD_PAD_Y},
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def team_table(teams: pd.DataFrame, kind: str) -> None:
    """A small ranked-teams table: Team | Measure | Won | Played, no index column.

    `teams` carries team_name, value, won, played (best or worst first, as
    ranked); `kind` is "percent" or "decimal" and sets how Measure is written.
    """
    table = pd.DataFrame({
        "Team": teams["team_name"],
        "Measure": [_PY[kind].format(float(v)) for v in teams["value"]],
        "Won": teams["won"].astype(int),
        "Played": teams["played"].astype(int),
    })
    st.dataframe(table, hide_index=True, width="stretch")


def nothing_to_show(what: str = "these filters") -> None:
    """The note shown when a filter leaves no rows."""
    st.info(f"No data for {what}. Widen the filters to see results.")


def _house(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height,
        margin={"l": 0, "r": 60, "t": 10, "b": 0},
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": TEXT, "size": 14},
        showlegend=False,
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, tickfont={"color": TEXT})
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, tickfont={"color": TEXT})
    return fig
