"""The house style holds: the chart helpers draw what design.md promises.

These run without the database. They guard the rules every view relies on,
so a change to dashboard/charts.py that breaks one shows up here first.
"""

import pandas as pd
from streamlit.testing.v1 import AppTest

from dashboard import charts

REGIONS = pd.DataFrame(
    {"region": ["North", "South", "East", "West"], "sales": [80.0, 830.0, 380.0, 260.0]}
)


def test_numbers_are_written_the_house_way():
    assert charts.fmt(1234.4, "money") == "$1,234"
    assert charts.fmt(5.65, "money") == "$5.65"  # small amounts keep their cents
    assert charts.fmt(1234, "count") == "1,234"
    assert charts.fmt(0.1234, "percent") == "12.3%"


def test_ranked_bar_puts_the_largest_on_top_in_the_accent():
    fig = charts.ranked_bar(REGIONS, "region", "sales")
    bar = fig.data[0]
    assert fig.layout.yaxis.categoryorder == "total ascending"  # largest drawn on top
    assert list(bar.y) == ["South", "East", "West", "North"]
    assert list(bar.marker.color) == [charts.ACCENT] + [charts.NEUTRAL] * 3


def test_ranked_bar_can_highlight_another_item():
    fig = charts.ranked_bar(REGIONS, "region", "sales", highlight="North")
    colors = dict(zip(fig.data[0].y, fig.data[0].marker.color))
    assert colors["North"] == charts.ACCENT
    assert colors["South"] == charts.NEUTRAL


def test_ranked_bar_keeps_only_the_top_items():
    fig = charts.ranked_bar(REGIONS, "region", "sales", top=2)
    assert list(fig.data[0].y) == ["South", "East"]


def test_trend_line_labels_the_latest_value():
    months = pd.DataFrame(
        {"month": pd.to_datetime(["2026-02-01", "2026-01-01"]), "orders": [120, 100]}
    )
    fig = charts.trend_line(months, "month", "orders", kind="count")
    assert fig.layout.annotations[0].text == "120"


def test_kpi_row_shows_each_tile_with_its_comparison():
    def page():
        from dashboard import charts

        charts.kpi_row(
            [
                {"label": "Revenue", "value": 2328.6, "kind": "money", "delta": 12.9, "versus": "vs last year"},
                {"label": "Customers", "value": 59, "kind": "count"},
            ]
        )

    app = AppTest.from_function(page).run()
    assert [m.value for m in app.metric] == ["$2,329", "59"]
    assert app.metric[0].delta == "+$13 vs last year"


def test_end_labels_never_overlap():
    """Lines that finish close together still get end labels that do not collide."""
    seasons = [2020, 2021, 2022]
    rows = []
    for name, ends in (("Top five", 0.585), ("All other teams", 0.486), ("Bottom five", 0.488),
                       ("Far below", 0.30)):
        rows += [{"season": s, "value": ends, "line": name} for s in seasons]
    fig = charts.compare_lines(pd.DataFrame(rows), "season", "value", "line", kind="percent")
    heights = sorted(a.y for a in fig.layout.annotations)
    span = 0.585 - 0.30
    assert len(heights) == 4
    gaps = [b - a for a, b in zip(heights, heights[1:])]
    assert min(gaps) >= charts.MIN_LABEL_GAP * span - 1e-9, gaps


def test_end_labels_keep_their_order_and_stay_put_when_apart():
    assert charts.spread_labels([0.1, 0.9], 0.8) == [0.1, 0.9]
    nudged = charts.spread_labels([0.488, 0.486], 0.3)  # bottom five above all other
    assert nudged[0] > nudged[1]


def test_shaded_band_is_labeled_above_the_plot():
    band = (1993.5, 1996.5, "League moved the line in, 1994-95 to 1996-97")
    df = pd.DataFrame({"season": [1993, 1994, 1996, 1997], "value": [1.0, 2.0, 3.0, 4.0]})
    fig = charts.trend_line(df, "season", "value", kind="count", shade=band)
    assert any(a.text == band[2] and a.yref == "paper" and a.y == 1 for a in fig.layout.annotations)


def test_compare_lines_marks_a_period_that_stands_alone_between_gaps():
    """A line needs two neighbors; a lone period between two gaps gets a dot so it still shows."""
    import pandas as pd
    from dashboard import charts
    nan = float("nan")
    df = pd.DataFrame({
        "season": [1992, 1993, 1994, 1995, 1996, 1997] * 2,
        "line": ["Playoffs"] * 6 + ["Regular season"] * 6,
        "value": [0.10, nan, 0.20, nan, 0.18, 0.17] + [0.09, 0.10, 0.15, 0.16, 0.17, 0.16],
    })
    fig = charts.compare_lines(df, "season", "value", "line", highlight="Playoffs")
    playoffs, regular = fig.data
    # 1992 and 1994 each have a gap on both sides (1992 is the first point); the rest join a line.
    assert list(playoffs.marker.size) == [charts.ALONE_DOT, 0, charts.ALONE_DOT, 0, 0, 0]
    assert set(regular.marker.size) == {0}          # a line with no gaps gets no dots
    assert playoffs.connectgaps is False            # and still no line through a gap (AC-31)
