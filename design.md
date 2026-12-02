# Design

How the dashboard looks: each screen as drawn, and the style rules every
chart follows. `/dashkit:design` draws the screens from `spec.md` and builds
`mockup.py`; `/dashkit:review-dashboard` checks the finished app against this
file. The rules live in code in `dashboard/charts.py` and
`.streamlit/config.toml`; change a rule here and there together. Once the
dashboard is finished, the team makes the look its own in Make it yours
(`/dashkit:make-it-yours`).

---

## Screens

Screen order: the cover, then **The bottom line** (the first screen after
the cover), then sections 1 to 4.

### Charts chosen

| Q | Question | Chart | Why |
|---|---|---|---|
| 1 | 3-pt share of shots; 3s attempted per team per game | Two line charts (`trend_line`), with the 1994-95 to 1996-97 shorter-line seasons shaded and labeled; 2012-13 marked missing | Change over time |
| 2 | 3-pt accuracy; share of points from 3s | Two line charts (`trend_line`), same shading and missing mark | Change over time |
| 3 | Share of shots before, during and after the shorter line | Three horizontal bars (`ranked_bar`, percent), "during" in the accent color | Three periods compared |
| 4, 12 | Win share, top five by accuracy vs the rest vs the bottom five | One chart, three lines (`compare_lines`), top five in the accent color | Change over time |
| 5, 12 | Win share, top five by attempts per game vs the rest vs the bottom five | Same as Q4 | Change over time |
| 4, 5, 12, 27 | The selected season's top five and bottom five, by accuracy and by attempts per game | Four small tables (`st.dataframe`): team, measure, won, played | Exact values to look up |
| 6 | Win share of the team that made more 3s | One line (`trend_line`), 50% marked in the caption | Change over time |
| 7 | Average winning margin; share of games won by 20+ | Two line charts (`trend_line`) | Change over time |
| 8 | Margin and lopsided share by 3-point gap band | Three horizontal bars of the lopsided share (`ranked_bar`, percent), average margin in each label | Three bands compared |
| 13 | Share of wins by 20+, top five vs the rest | Two charts (accuracy, attempts), two lines each (`compare_lines`) | Change over time |
| 9 | Playoffs vs regular season: share of shots; accuracy | Two charts, two lines each (`compare_lines`); seasons with no playoffs are gaps | Change over time |
| 10 | Win share of the team that made more 3s, playoffs vs regular season | Two horizontal bars (`ranked_bar`, percent) | Two groups compared |
| 11 | Share of games won by 20+, playoffs vs regular season | Two horizontal bars (`ranked_bar`, percent) | Two groups compared |
| 14 | One-line answer to each brief question | Four rows: question, figures, one-sentence takeaway (no chart) | Words and exact figures at a glance |

### Headline tiles

| Screen | Tiles (each against a comparison) |
|---|---|
| The bottom line | 3-pt share of shots 38.8% (vs 3.8% in 1985-86); top-five win share by accuracy 58.5% (vs bottom five 38.0%); lopsided games 15.6% (vs 12.8% in 1985-86); playoff win share of the team with more 3s 67.4% (vs 65.7% regular season) |
| 1. How far the shift has gone | Share of shots 38.8% (vs 3.8%); attempts per game 34.2 (vs 3.4); accuracy 36.0% (vs 28.6%); share of points 32.3% (vs 2.6%). All against 1985-86. |
| 2. Whether three-point shooting wins | For the selected season: top five by accuracy win share (vs the rest); top five by attempts win share (vs the rest); bottom five by accuracy win share; win share of the team with more 3s (vs 42.8% in 1985-86) |
| 3. Whether games are more lopsided | Average margin 11.2 points (vs 10.8); lopsided 15.6% (vs 12.8%); lopsided when out-made by 6+ 25.1% (vs 11.8% at 0 to 2) |
| 4. Whether the playoffs differ | For the selected range, playoffs vs regular season: 3-pt share of shots; win share of the team with more 3s (67.4% vs 65.7% by default); lopsided share (20.0% vs 16.0% by default) |

<The text wireframe of each screen goes below, drawn in step 2.>

---

## Make it yours

<What your team made its own, and why, in a few sentences, in your own words. Written at the end of /dashkit:make-it-yours.>

---

## Style rules

These are the house style. Until Make it yours, change a rule only for a
reason the stakeholder gives; in Make it yours the look is the team's to
change, with this file updated in the same commit.

### Page

- Each screen opens with one sentence stating the main takeaway, then a row
  of three or four headline numbers (`charts.kpi_row`), each shown against a
  comparison: last year, a target, or the average.
- Then one section per framed question, in the order the stakeholder's
  decision needs them.
- Filters sit in the sidebar and apply to the whole screen. Their defaults
  show the most recent complete period.
- The cover page, where the app opens, is the exception to the rules above:
  it shows the database's name and the stakeholder brief, word for word, and
  needs no takeaway, headline numbers, or filters. How it looks is the
  team's, from Make it yours.

### Choosing a chart

| The question compares | Chart | Helper |
|---|---|---|
| Items ranked by size | Horizontal bars, largest at the top | `charts.ranked_bar` |
| Change over time | A line | `charts.trend_line` |
| Shares of a whole (up to five parts) | Horizontal bars of percentages, not a pie | `charts.ranked_bar(kind="percent")` |
| Exact values someone will look up | A table | `st.dataframe` |
| Two or three groups over time | Lines: the group the headline is about in the accent color, the others gray, each labeled at its end; optional light band for a period, and a mark for a missing period | `charts.compare_lines` (`trend_line` takes the same `shade` and `missing`) |

Anything else (a distribution, two measures against each other): agree on
the chart with the team before building it, and add a row here.

### Words

- Every section's headline states its takeaway with the number, computed
  from the data: "The South earns 35% of sales", not "Sales by region"
  (`charts.headline`).
- Under the headline, one caption: the metric, its period, and its filters,
  as `spec.md` defines them.
- Labels in plain words, never column names: "Revenue", not
  `total_revenue`. Sentence case.

### Numbers

- Money in whole dollars ($1,234), with cents under $10 ($5.65); counts
  with separators (1,234); percentages to one decimal (12.3%).
- Bars start at zero.

### Color

- One accent color for what the headline is about; neutral gray for
  everything else; red only for a loss or a miss.
- A category keeps the same color on every chart.
- Color never carries a meaning alone: the headline or a label says it too.
- Nothing decorative: no 3-D, no background images, gridlines only where
  reading a value needs them.

### When there is nothing to show

- A filter that leaves no rows shows a short note (`charts.nothing_to_show`)
  in place of an error or an empty chart.
