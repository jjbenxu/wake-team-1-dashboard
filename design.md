# Design

How the dashboard looks: each screen as drawn, and the style rules every
chart follows. `/dashkit:design` draws the screens from `spec.md` and builds
`mockup.py`; `/dashkit:review-dashboard` checks the finished app against this
file. The rules live in code in `dashboard/charts.py` and
`.streamlit/config.toml`; change a rule here and there together. Once the
dashboard is finished, the team makes the look its own in Make it yours
(`/dashkit:make-it-yours`).

**Status: signed off by Jordan Riggs (Design Lead) on 2026-12-02.** The screens and style rules below are
approved to build (design merged in PR #29). Change them only with the Design
Lead's OK, and change a rule here and in code together.

---

## Screens

Screen order: the cover, then **The bottom line** (the first screen after
the cover), then sections 1 to 4.

### Charts chosen

| Q | Question | Chart | Why |
|---|---|---|---|
| 1 | 3-pt share of shots; 3s attempted per team per game | Two line charts (`trend_line`), with the 1994-95 to 1996-97 seasons shaded and labeled "League moved the line in, 1994-95 to 1996-97"; 2012-13 marked missing | Change over time |
| 2 | 3-pt accuracy; share of points from 3s | Two line charts (`trend_line`), same shading and missing mark | Change over time |
| 3 | Share of shots before, during and after the shorter line | Three horizontal bars (`ranked_bar`, percent), "during" in the accent color | Three periods compared |
| 4, 12 | Win share, top five by accuracy vs the rest vs the bottom five | One chart, three lines (`compare_lines`), top five in the accent color | Change over time |
| 5, 12 | Win share, top five by attempts per game vs the rest vs the bottom five | Same as Q4 | Change over time |
| 4, 5, 12, 27 | The selected season's top five and bottom five, by accuracy and by attempts per game | Four small tables (`st.dataframe`): team, measure, won, played | Exact values to look up |
| 6 | Win share of the team that made more 3s | One line (`trend_line`) with a thin gray 50% reference line, labeled "50%: a coin flip" | Change over time |
| 7 | Average winning margin; share of games won by 20+ | Two line charts (`trend_line`) | Change over time |
| 8 | Margin and lopsided share by 3-point gap band | Three horizontal bars of the lopsided share (`ranked_bar`, percent), average margin in each label | Three bands compared |
| 13 | Share of wins by 20+, top five vs the rest | Two charts (accuracy, attempts), two lines each (`compare_lines`) | Change over time |
| 9 | Playoffs vs regular season: share of shots; accuracy | Two charts, two lines each (`compare_lines`); playoff seasons missing from the data (1993-94, 1995-96, 1999-00, 2001-02, 2005-06) are gaps, flagged "Missing from the data"; band shown | Change over time |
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
| 4. Whether the playoffs differ | For the selected range, playoffs vs regular season, all pooled over the range: 3-pt share of shots; win share of the team with more 3s (67.4% vs 65.7% by default); lopsided share (20.0% vs 16.0% by default) |

### Drawings

Six screens, one page each, switched from the sidebar menu (pages, not tabs,
so each page keeps its own sidebar filter). The takeaway sentences below show
the 2022-23 / default-filter wording; the app computes them from the data.
Each section's headline is its takeaway with the number (`charts.headline`),
with one caption under it (metric, period, filters).

#### Cover (first in the menu)

```
+------------------------------------------------------------------+
| Should the three-point line move back?                            |
| Courtside Basketball · Prepared for Aubrey Lamar · Rules review,  |
| June 18                                                           |
| Database: courtside                                               |
| [i] Regular season and playoff games only, 1985-86 to 2022-23.    |
|     Preseason and All-Star games excluded.                        |
|                                                                   |
| The three claims behind the proposal                              |
| +-----------------+ +-----------------+ +-----------------+       |
| | Over-reliant on | | Clubs cannot    | | Too many games  |       |
| | the long-range  | | succeed without | | are decided     |       |
| | shot            | | it              | | early           |       |
| | 3.8% of shots   | | Top five by     | | Won by 20+:     |       |
| | in 1985-86,     | | accuracy won    | | 12.8% in        |       |
| | 38.8% in 2022-23| | 58.5%; bottom   | | 1985-86, 15.6%  |       |
| |                 | | five 38.0%;     | | in 2022-23      |       |
| |                 | | bottom five by  | |                 |       |
| |                 | | attempts 48.8%  | |                 |       |
| | Verdict comes   | | Verdict comes   | | Verdict comes   |       |
| | from the real   | | from the real   | | from the real   |       |
| | data            | | data            | | data            |       |
| | > Section 1     | | > Section 2     | | > Section 3     |       |
| +-----------------+ +-----------------+ +-----------------+       |
|                                                                   |
| Go to a section                                                   |
| > The bottom line  > 1  > 2  > 3  > 4   (st.page_link, real menu) |
|                                                                   |
| The stakeholder brief                                             |
| +---------------------------------------------------------------+ |
| | [the brief, word for word, always visible, no expander]       | |
| +---------------------------------------------------------------+ |
+------------------------------------------------------------------+
Sidebar: page menu only. Look is the team's, from Make it yours.
Every figure on the cover comes from spec.md (AC-24, AC-22, AC-6, AC-12).
Card 3 carries the note "Measured by final margin; the data does not show
when a game was decided."
The cover gives no recommendation and no verdict; the placeholder stays
until the real data is in.
```

#### The bottom line (first screen after the cover)

```
+------------------------------------------------------------------+
| TAKEAWAY: Three-pointers went from 3.8% to 38.8% of shots, and    |
| the figures below show what goes with that. The call is yours.    |
+------------------------------------------------------------------+
| [38.8% share of shots] [58.5% top five win] [15.6% lopsided]      |
| [67.4% playoff win share of team with more 3s]                    |
|  vs 3.8% in 1985-86     vs 38.0% bottom five  vs 12.8% in 1985-86 |
|                                         vs 65.7% regular season   |
+------------------------------------------------------------------+
| A  How far has shot selection shifted?        (Q14, from Q1)      |
|    38.8% of shots in 2022-23, up from 3.8% in 1985-86 and from    |
|    33.8% in 2017-18.                                              |
|    Points toward moving the line back if: the 2022-23 share is    |
|    higher than the 2017-18 share.                                 |
|    Points toward leaving it if: it is the same or lower.          |
| B  Do the best three-point teams win more?    (Q14, from Q4, Q12) |
|    58.5% for the top five by accuracy vs 48.3% for the rest; the  |
|    bottom five won 38.0%.                                         |
|    Back if: the top five won a higher share than the rest AND the |
|    bottom five won less than half.                                |
|    Leave if: either part fails (a tie counts toward leaving).     |
| C  Are games more lopsided?                   (Q14, from Q7)      |
|    15.6% won by 20+ in 2022-23, up from 12.8% in 1985-86; 25.1%   |
|    where one team made 6+ more threes vs 11.8% for a gap of 0-2.  |
|    Back if: the 20+ share is higher in 2022-23 than in 1985-86    |
|    AND higher in the 6+ gap band than in the 0-to-2 band.         |
|    Leave if: either part fails (a tie counts toward leaving).     |
| D  Is the playoff picture different?          (Q14, from Q10)     |
|    2013-14 to 2022-23: team with more 3s won 67.4% of playoff     |
|    games, 65.7% of regular-season games (Q10); 3s were 36.1% of   |
|    playoff shots, 33.9% of regular-season shots (Q15, AC-24).     |
|    Back if: the playoff share of shots is higher AND the team     |
|    with more 3s won a higher share of playoff than regular-season |
|    games.                                                         |
|    Leave if: either part fails (a tie counts toward leaving).     |
+------------------------------------------------------------------+
| (the recommendation panel sits here, under row D; drawn below)    |
+------------------------------------------------------------------+
Sidebar: page menu only. No filters; figures are fixed.
Format: tile row, then four rows (st.container), then the panel, no chart. Q15 sits inside row D, not in a fifth row.
```

**The recommendation panel (question 16, AC-29, AC-30)**: one bordered
container (`st.container(border=True)`) directly under row D, the last thing
on the screen, so the reader meets the four lines before the lean.

```
+------------------------------------------------------------------+
| Recommendation: which way the evidence leans        (subheader)   |
|                                                                   |
| A  How far has shot      38.8% in 2022-23 against   Points toward |
|    shot selection...     33.8% in 2017-18 (all      moving the    |
|                          games; 1,312 in 2017-18)   line back     |
| B  Do the best teams     Top five 58.5% against the Points toward |
|    win more?             rest 48.3%; bottom five    moving the    |
|                          38.0%, under half          line back     |
| C  More lopsided?        15.6% against 12.8%;       Points toward |
|                          25.1% (gap of 6+) against  moving the    |
|                          11.8% (gap of 0 to 2)      line back     |
| D  Different in the      Playoff share of shots     Points toward |
|    playoffs?             36.1% against 33.9%; won   moving the    |
|                          67.4% against 65.7%        line back     |
|                                                                   |
| THE EVIDENCE LEANS TOWARD MOVING THE LINE BACK. All four          |
| comparisons point toward moving it. The decision is Aubrey's.     |
|                                                                   |
| (gray caption, not counted) Background: the last time the line    |
| moved, 10.3% of shots were threes before the shorter line, 20.2%  |
| during it and 16.5% after. Playoffs for 1993-94, 1995-96 and      |
| 1999-00 are missing from the data.                                |
| (gray caption) Fixed figures; nothing here changes with a filter. |
| A tie counts toward leaving it.                                   |
+------------------------------------------------------------------+
```

- Each row is the comparison's figures and a plain-text label, "Points toward
  moving the line back" or "Points toward leaving it". Color never carries
  the label, and no row is red or green.
- The lean sentence follows the spec's rule: 3 or 4 of the four toward
  moving, "leans toward moving the line back"; 3 or 4 toward leaving, "leans
  toward leaving it"; 2 and 2, "shows no clear lean". It is the one bold
  sentence in the panel and always says the decision is Aubrey's.
- The shorter-line figures (10.3%, 20.2%, 16.5%) are background and sit
  outside the count of four. The note that the playoffs for 1993-94, 1995-96
  and 1999-00 are missing stays: each of the three periods lacks one year.
- The panel's wording never uses "cause", "causes", "because of", "prove" or
  "proves" (AC-30). Its figures are fixed: no filter reaches it.

#### 1. How far the shift has gone (Brief question A)

```
+------------------------------------------------------------------+
| TAKEAWAY: Three-pointers went from 3.8% to 38.8% of all shots.    |
+------------------------------------------------------------------+
| [38.8% share]  [34.2 attempts/game] [36.0% accuracy] [32.3% pts]  |
|  vs 3.8%        vs 3.4               vs 28.6%         vs 2.6%     |
+------------------------------------------------------------------+
| Q1  Three-point share of shots                                    |
|     (trend_line, full width, band on 1994-97, 2012-13 missing)    |
+------------------------------------------------------------------+
| Q1  Attempts per team per game                                    |
|     (trend_line, full width, same band, 2012-13 missing)          |
+------------------------------------------------------------------+
| Q2  Three-point accuracy                                          |
|     (trend_line, full width, band, 2012-13 missing)               |
+------------------------------------------------------------------+
| Q2  Share of points from 3s                                       |
|     (trend_line, full width, band, 2012-13 missing)               |
+------------------------------------------------------------------+
| Q3  Share of shots before, during, after the shorter line         |
|     (ranked_bar, percent: during 20.2% / after 16.5% / before 10.3%)|
+------------------------------------------------------------------+
Sidebar: page menu. No filters (all 37 seasons shown).
Band label on EVERY trend chart in the dashboard (all sections): "League moved the line in,
1994-95 to 1996-97", written above the plot area so it never covers a line.
Confirmed 3-point attempts per team per game: 9.9 (1993-94), 15.3 (1994-95),
16.8 (1996-97), 12.7 (1997-98).
Q3 carries a note: the playoffs for 1993-94 (before), 1995-96 (during) and 1999-00 (after) are missing from the data.
```

#### 2. Whether three-point shooting wins (Brief question B)

```
+------------------------------------------------------------------+
| TAKEAWAY: In 2022-23 the top five three-point teams won 58.5% of  |
| games, all other teams 48.3%.                                     |
+------------------------------------------------------------------+
| [58.5% top 5 accuracy] [57.1% top 5 attempts] [38.0% bottom 5]    |
|  vs 48.3% all other     vs 48.6% all other      vs 48.3% all other|
| [66.9% team with more 3s]                                         |
|  vs 42.8% in 1985-86                                              |
+------------------------------------------------------------------+
| Q4, Q12  Win share by accuracy: top five / all other / bottom five|
|          (compare_lines, top five in accent, 2012-13 missing)     |
+------------------------------------------------------------------+
| Q5, Q12  Win share by attempts per game: top five / all other /  |
|          bottom five (compare_lines, same)                       |
+------------------------------------------------------------------+
| The selected season's teams (st.dataframe, four small tables)     |
| Top five by accuracy | Top five by attempts per game              |
| Bottom five by acc.  | Bottom five by attempts per game           |
|   columns: Team | Measure | Won | Played                          |
+------------------------------------------------------------------+
| Q6  Win share of the team that made more 3s (trend_line,          |
|     thin gray 50% line labeled "50%: a coin flip", 2012-13 missing)|
+------------------------------------------------------------------+
Sidebar: page menu; Season (select box, 37 seasons, default 2022-23,
2012-13 not offered). The filter moves the tiles and the four tables;
the season-by-season charts never move.
```

#### 3. Whether games are more lopsided (Brief question C)

```
+------------------------------------------------------------------+
| TAKEAWAY: Games won by 20+ points rose from 12.8% to 15.6%, and   |
| reach 25.1% when one team out-makes the other by 6+ threes.       |
+------------------------------------------------------------------+
| [Average winning margin] [Games won by 20+] [Lopsided when out-   |
|  11.2 pts]                15.6%]               made by 6+  25.1%]  |
|  vs 10.8 pt in 1985-86    vs 12.8% in 1985-86  vs 11.8% at 0 to 2  |
+------------------------------------------------------------------+
| Q7  Average winning margin                                        |
|     (trend_line, full width, missing 2012-13)                     |
+------------------------------------------------------------------+
| Q7  Share of games won by 20+ points                              |
|     (trend_line, full width, missing 2012-13)                     |
+------------------------------------------------------------------+
| Q8  Lopsided share by three-point gap (ranked_bar, percent)       |
|     6+ made: 25.1%, avg margin 13.8 / 3 to 5: 14.2%, 10.9 /       |
|     0 to 2: 11.8%, 10.4                                           |
+------------------------------------------------------------------+
| Q13 Share of wins by 20+, top five vs all other teams, by         |
|     accuracy (compare_lines, full width)                          |
+------------------------------------------------------------------+
| Q13 The same, by attempts (compare_lines, full width)             |
+------------------------------------------------------------------+
Sidebar: page menu. No filters (all 37 seasons shown).
Charts are stacked one per row at full width, like section 2: they read
better on a projector and leave room for the labels at the line ends.
```

#### 4. Whether the playoffs differ (Brief question D)

```
+------------------------------------------------------------------+
| TAKEAWAY: Over 2013-14 to 2022-23 the team with more threes won   |
| 67.4% of playoff games and 65.7% of regular-season games.         |
+------------------------------------------------------------------+
| [36.1% playoff 3-pt share] [67.4% playoff win share] [20.0% lopsided]|
|  vs 33.9% regular season    vs 65.7% regular season  vs 16.0%     |
|  (all three tiles follow the season range; the first is pooled    |
|   over the range; AC-28 gives 36.1% vs 33.9% for 2013-14 to 2022-23)|
+------------------------------------------------------------------+
| Q9  Share of shots: playoffs vs regular season (compare_lines)    |
|     |  Accuracy: playoffs vs regular season (compare_lines)       |
|     (playoff seasons "Missing from the data" are gaps, flagged by  |
|      dotted lines and one note below the axis; band on both; a    |
|      note says 1995-96 playoffs are missing; ignores the filter)  |
+------------------------------------------------------------------+
| Q10 Win share of team with more 3s    | Q11 Share won by 20+      |
|     (ranked_bar, percent: playoffs,   |     (ranked_bar, percent: |
|      regular season)                  |      playoffs, reg season)|
+------------------------------------------------------------------+
| If the range has no playoff games: a short note (nothing_to_show) |
| replaces the playoff bar, no error, no zero.                      |
+------------------------------------------------------------------+
Sidebar: page menu; Season range (two select boxes, first and last season,
default 2013-14 to 2022-23). Filters move Q10, Q11 and all three tiles;
Q9 never moves.
```

---

## Make it yours

We turned the dashboard into a "Committee Evidence File", because Aubrey is
taking it into a rules committee and it should read like a case file, not a
school report.

- **The look.** Deep navy with one ember-orange accent and a hardwood tan for
  highlights, in place of the white and blue. Orange always means
  three-pointers, on every tile and chart, so the color itself carries the
  subject. Tiles, charts and the page menu sit on rounded cards and pills.
  The colors live in `dashboard/theme.py`, `dashboard/charts.py` and
  `.streamlit/config.toml`, and change together.
- **The cover.** The app now opens on a cover that asks the committee's
  question, "Should the three-point line move back?", names the database
  (courtside), and shows the stakeholder brief word for word. A half-court
  drawing shows the current line and a deeper one; it is an illustration
  only, and says so, because the data records whether a shot was a three,
  not how far out it was taken. Three cards set out the three claims behind
  the proposal, each with one figure from the data (38.8%, 58.5%, 15.6%) and
  a link to the section that tests it. The cover gives no verdict: one line
  under the title says the verdict comes from the data.
- **Motion.** A short basketball intro (under a second) plays once per visit,
  and each page fades in. Both are switched off for readers whose device
  asks for reduced motion.

What did not change: every figure, chart choice, filter and style rule below.
The cover's three figures are checked against the data by their own tests.

---

## Style rules

These are the house style. Until Make it yours, change a rule only for a
reason the stakeholder gives; in Make it yours the look is the team's to
change, with this file updated in the same commit.

### Page

- Each screen opens with one sentence stating the main takeaway, then a row
  of three or four headline numbers (`charts.kpi_row`), each shown against a
  comparison: last year, a target, or the average. The change is written
  in neutral gray with no arrow (never green or red: a tile gives evidence,
  not a verdict), and sits under the number as plain small gray text with
  no arrow or pill. Labels are short (about 24 characters); what every tile
  shares, such as the season, goes in one caption above the row. A season
  such as 1985-86 never breaks across lines, and the big numbers sit on one
  line.
- Then one section per framed question, in the order the stakeholder's
  decision needs them.
- Season-by-season line charts are stacked one per row at full width, never
  side by side, and share one moderate height (`charts.LINE_CHART_HEIGHT`,
  300 px) so about two fit on a laptop screen.
- Filters sit in the sidebar and apply to the whole screen. Their defaults
  show the most recent complete period.
- The cover page, where the app opens, is the exception to the rules above:
  it must show the database's name ("Database: courtside") and the
  stakeholder brief, word for word (course requirement). It also shows the
  title, who it is prepared for and the review date, the scope note, one card for each of the brief's three claims (the claim in the
  brief's words, a spec.md figure, the placeholder "Verdict comes from the
  real data", and a link to its section), links to every section, and the
  stakeholder brief, word for word and always visible. It needs no takeaway,
  no recommendation and no filters, and links use the app's real page
  navigation (`st.page_link`). How it looks is the
  team's, from Make it yours.

### Choosing a chart

| The question compares | Chart | Helper |
|---|---|---|
| Items ranked by size | Horizontal bars, largest at the top | `charts.ranked_bar` |
| Change over time | A line | `charts.trend_line` |
| Shares of a whole (up to five parts) | Horizontal bars of percentages, not a pie | `charts.ranked_bar(kind="percent")` |
| Exact values someone will look up | A table | `st.dataframe` |
| Two or three groups over time | Lines: the group the headline is about in the accent color, the others gray, each labeled at its end; optional light band for a period, and a mark for a missing period | `charts.compare_lines` (`trend_line` takes the same `shade` and `missing`; `trend_line` also takes `reference` for a labeled reference line) |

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
- The comparison group for the top five is labeled "All other teams" on
  charts and tiles, and each caption that uses it says what it is: every
  team outside the top five, the bottom five included.

### Numbers

- Money in whole dollars ($1,234), with cents under $10 ($5.65); counts
  with separators (1,234); percentages to one decimal (12.3%); averages such as attempts per game or points of margin to one decimal (34.2).
- A tile's change against its comparison, when both are percentages, is
  written in points: "+35.0 pts", not "+35.0%".
- Bars start at zero.
- A time axis names seasons the way the text does ("1999-00", not "2000"),
  with a label every ten seasons, and ends at the last season with data
  (`tick_label` on `trend_line` and `compare_lines`). The "Missing from the
  data" note sits below the season labels with clear space between them.
- **Rule for the real build: never interpolate a missing season.** A season
  with no data (2012-13 regular season; playoffs for 1993-94, 1995-96,
  1999-00, 2001-02, 2005-06) is always a gap in the line, marked "Missing
  from the data". Do not fill it by drawing across it, averaging its
  neighbors, or carrying a value forward, and do not call it "no playoffs".
  (The mockup's made-up numbers may fill gaps; the build must not.)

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
