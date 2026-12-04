"""Issue #31: the evidence lean behind the recommendation panel (AC-29).

The panel shows four fixed comparisons, one per brief question, and one lean.
These tests check the figures and the rule; tests/test_view_bottom_line.py
checks the panel on screen.

Each reconciliation test checks that the dashboard's figure equals an
independent query's answer and the value written in the spec. The independent
queries take a different road from the dashboard: each game as two team rows
with the winner from the recorded result and the margin from the recorded
plus-minus (tests/test_metrics_playoffs.py), and every team's season totals
ranked here (tests/test_metrics_groups.py).

The rule test needs no database: it feeds made-up figures to the two rule
functions.
"""

import pandas as pd
import pytest

from dashboard.metrics import (
    comparison_directions,
    evidence_comparisons,
    evidence_lean,
    read_sql,
)
from test_metrics_groups import INDEPENDENT_TEAM_SEASONS, independent_groups
from test_metrics_playoffs import DEFAULT_RANGE, RANGE_BY_TYPE, TEAM_ROWS

BIG_WIN = "1.0 * SUM(CASE WHEN wl = 'W' AND plus_minus >= 20 THEN 1 ELSE 0 END) / (COUNT(*) / 2)"

# The league figures the comparisons name, one row each.
LEAGUE_FIGURES = TEAM_ROWS + f"""
SELECT 'shots_2022' AS name, 1.0 * SUM(fg3a) / SUM(fga) AS value FROM in_scope WHERE season = 2022
UNION ALL
SELECT 'shots_2017', 1.0 * SUM(fg3a) / SUM(fga) FROM in_scope WHERE season = 2017
UNION ALL
SELECT 'games_2017', COUNT(*) / 2 FROM in_scope WHERE season = 2017
UNION ALL
SELECT 'big_2022', {BIG_WIN} FROM in_scope WHERE season = 2022
UNION ALL
SELECT 'big_1985', {BIG_WIN} FROM in_scope WHERE season = 1985
UNION ALL
SELECT 'band_high', {BIG_WIN} FROM in_scope WHERE ABS(fg3m - opp_fg3m) >= 6
UNION ALL
SELECT 'band_low', {BIG_WIN} FROM in_scope WHERE ABS(fg3m - opp_fg3m) <= 2
"""


def by_part(engine):
    """The comparison parts as the dashboard computes them, by question and part."""
    return evidence_comparisons(engine).set_index(["question", "part"])


@pytest.fixture(scope="module")
def league(engine):
    return read_sql(engine, LEAGUE_FIGURES).set_index("name")["value"].astype(float)


def pct(value):
    """A share as the screen writes it: 0.388 -> '38.8%'."""
    return f"{float(value) * 100:.1f}%"


def check(comparisons, question, part, value, against, shown):
    """One comparison part equals the independent figures and shows the spec's values."""
    row = comparisons.loc[(question, part)]
    assert float(row["value"]) == pytest.approx(value, rel=1e-9), (question, part, "value")
    assert float(row["against"]) == pytest.approx(against, rel=1e-9), (question, part, "against")
    assert (pct(row["value"]), pct(row["against"])) == shown, (question, part)


def test_ac29_evidence_lean_comparison_a_reconciles(engine, league):
    """A: 38.8% of shots in 2022-23 against 33.8% in 2017-18, all games (1,312 in 2017-18)."""
    comparisons = by_part(engine)
    check(comparisons, "A", 1, league["shots_2022"], league["shots_2017"], ("38.8%", "33.8%"))
    assert comparisons.loc[("A", 1), "rule"] == "higher"
    assert int(comparisons.loc[("A", 1), "games"]) == int(league["games_2017"]) == 1312
    assert list(comparisons.loc["A"].index) == [1], "question A has one part"
    assert comparison_directions(evidence_comparisons(engine))["A"] == "moving"


def test_ac29_evidence_lean_comparisons_b_c_d_reconcile(engine, league):
    """B, C and D: each figure equals an independent answer and the value in AC-29."""
    comparisons = by_part(engine)
    # B: 2022-23, regular season, teams ranked by three-point accuracy.
    team_seasons = read_sql(engine, INDEPENDENT_TEAM_SEASONS)
    share = {}
    for group in ("top", "rest", "bottom"):
        won, played = independent_groups(team_seasons, "accuracy", group, "won", "played")[2022]
        share[group] = won / played
    check(comparisons, "B", 1, share["top"], share["rest"], ("58.5%", "48.3%"))
    check(comparisons, "B", 2, share["bottom"], 0.5, ("38.0%", "50.0%"))
    assert comparisons.loc[("B", 1), "rule"] == "higher"
    assert comparisons.loc[("B", 2), "rule"] == "lower", "the bottom five must win less than half"

    # C: games won by 20 points or more, by season and by three-point gap band.
    check(comparisons, "C", 1, league["big_2022"], league["big_1985"], ("15.6%", "12.8%"))
    check(comparisons, "C", 2, league["band_high"], league["band_low"], ("25.1%", "11.8%"))

    # D: 2013-14 to 2022-23, playoffs against the regular season.
    first, last = DEFAULT_RANGE
    by_type = read_sql(engine, RANGE_BY_TYPE, {"first": first, "last": last}).set_index("season_type")
    play, regular = by_type.loc["Playoffs"], by_type.loc["Regular Season"]
    check(comparisons, "D", 1, float(play["share_of_shots"]), float(regular["share_of_shots"]), ("36.1%", "33.9%"))
    check(comparisons, "D", 2, float(play["more_threes"]), float(regular["more_threes"]), ("67.4%", "65.7%"))

    # Seven parts in all, and with these figures all four questions point toward moving.
    assert [tuple(i) for i in comparisons.index] == [
        ("A", 1), ("B", 1), ("B", 2), ("C", 1), ("C", 2), ("D", 1), ("D", 2)]
    directions = comparison_directions(evidence_comparisons(engine))
    assert directions == {"A": "moving", "B": "moving", "C": "moving", "D": "moving"}
    assert evidence_lean(directions) == "moving"


def parts(*rows):
    """Made-up comparison parts: (question, part, value, against, rule)."""
    return pd.DataFrame(rows, columns=["question", "part", "value", "against", "rule"])


def test_ac29_lean_rule_three_of_four_and_ties():
    """3 or 4 of four give a lean, 2 and 2 give none, and a tie counts toward leaving it."""
    def lean(moving):
        letters = "ABCD"
        return evidence_lean({q: ("moving" if i < moving else "leaving") for i, q in enumerate(letters)})

    assert lean(4) == "moving" and lean(3) == "moving"
    assert lean(2) == "none"
    assert lean(1) == "leaving" and lean(0) == "leaving"

    directions = comparison_directions(parts(
        ("A", 1, 0.40, 0.30, "higher"),                                   # higher: moving
        ("B", 1, 0.60, 0.50, "higher"), ("B", 2, 0.50, 0.50, "lower"),    # second part ties: leaving
        ("C", 1, 0.20, 0.20, "higher"), ("C", 2, 0.30, 0.10, "higher"),   # first part ties: leaving
        ("D", 1, 0.36, 0.34, "higher"), ("D", 2, 0.60, 0.65, "higher"),   # second part fails: leaving
    ))
    assert directions == {"A": "moving", "B": "leaving", "C": "leaving", "D": "leaving"}
    assert evidence_lean(directions) == "leaving"

    # The 'lower' rule holds only when the value is under the comparison.
    under = comparison_directions(parts(("B", 1, 0.60, 0.50, "higher"), ("B", 2, 0.49, 0.50, "lower")))
    over = comparison_directions(parts(("B", 1, 0.60, 0.50, "higher"), ("B", 2, 0.51, 0.50, "lower")))
    assert under == {"B": "moving"} and over == {"B": "leaving"}
