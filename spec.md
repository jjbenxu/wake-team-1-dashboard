# Dashboard spec

Source brief: `briefs/stakeholder-email.md`

## Stakeholder and decision

**Reader:** Aubrey Lamar, Head of League Operations, Courtside Basketball. Aubrey is the only reader the dashboard is designed for.

**When it is used:** Aubrey opens it while preparing for the annual rules review on June 18, and has limited time in front of the committee, so each screen must give its answer at a glance.

**Decision:** one decision: whether to recommend for or against moving the three-point line back, to the competition committee. How far to move the line is not part of it: the data records whether a shot was a three-pointer, not its distance.

**What would point each way.** The dashboard lays out the evidence; the recommendation is Aubrey's.

- *Toward moving the line back:* three-pointers keep taking a larger share of shots; the best three-point shooting teams win clearly more than the rest and the worst win clearly less; lopsided games have become more common, most of all where one team out-shoots the other from three; and the playoffs show the same pattern.
- *Toward leaving it:* the share of shots has levelled off; teams that shoot the three poorly or rarely still win about as often as everyone else; lopsided games are no more common than they were; or the playoffs do not show the pattern.

## Framed questions

"The modern era" is the 1985–86 season through the 2022–23 season, 38 seasons, counting regular-season and playoff games only. 1985–86 is the first season in which every game records three-point attempts. Two gaps in the data sit inside it: the 2012–13 regular season is missing (only its 85 playoff games are present), and the playoff games of five seasons are missing (1993–94, 1995–96, 1999–00, 2001–02, 2005–06). Season-by-season figures leave 2012–13 out and mark it as missing, so they show 37 seasons; figures pooled over several seasons use every game in scope.

**Brief question A: how has shot selection shifted over the modern era?**

1. In each season of the modern era, what share of all shots taken were three-pointers, and how many three-pointers did a team attempt per game?
2. In each season, what share of three-point attempts went in, and what share of all points came from three-pointers?
3. How did the three-point share of shots change in the seasons just before, during and after the league's shorter line of 1994–95 to 1996–97? (The dates of the shorter line come from league history, not from the database; the spec treats them as fixed.)

**Brief question B: do the best three-point shooting teams win more?**

"Best" is measured two ways, kept separate: accuracy (the share of a team's three-point attempts that go in) and volume (three-point attempts per game). On each measure, the best teams are the top five of that season. A team is a franchise, tracked by team id, so a franchise that moved or changed its name stays one team. Wherever a team is named on screen, it carries the name it used in that season (for example Seattle SuperSonics in 2005–06, Oklahoma City Thunder in 2022–23). Questions 4 and 5 count regular-season games only, because every team plays about the same number of them. "The selected season" is one season the reader picks with a filter; it defaults to 2022–23, and the screen names that season's top five teams on each measure.

4. In each season, what share of their games did the top five teams by three-point accuracy win, compared with the rest of the league?
5. In each season, what share of their games did the top five teams by three-point attempts per game win, compared with the rest of the league?
6. In each season, in what share of games did the team that made more three-pointers win? (Regular-season and playoff games; games where both teams made the same number are left out.)
12. In each season, what share of their games did the bottom five teams by three-point accuracy win, and the bottom five by three-point attempts per game? (Regular season only. This tests the claim that a team cannot succeed without the three: the bottom five are the five ranked lowest on the same ranking that gives the top five.)

**Brief question C: are strong three-point teams making games more lopsided?**

A lopsided game is one won by 20 points or more.

7. In each season, what was the average winning margin, and what share of games were won by 20 points or more?
8. Across the modern era, how does the final margin grow as one team out-makes the other from three: by 0 to 2 three-pointers, 3 to 5, or 6 or more?
13. In each season, what share of the top five teams' wins were by 20 points or more, compared with the rest of the league's wins? (Regular season only; shown for the top five by accuracy and for the top five by attempts per game.)

**Brief question D: does any of this look different in the playoffs than in the regular season?**

"The selected seasons" is a range of seasons the reader picks with a filter. It defaults to the last ten seasons in the data, 2013–14 to 2022–23. A range is used because one postseason has only about 80 games.

9. In each season, how did the three-point share of shots and three-point accuracy in the playoffs compare with the regular season? (Seasons whose playoff games are missing from the data are skipped.)
10. Over the selected seasons, in what share of games did the team that made more three-pointers win, in the playoffs compared with the regular season?
11. Over the selected seasons, what share of games were won by 20 points or more, in the playoffs compared with the regular season?
15. Over the selected seasons, what share of all shots were three-pointers, in the playoffs compared with the regular season?

**The bottom line**

Aubrey has limited time, so the dashboard also answers all four brief questions in one place.

14. What is the one-line answer to each of the four brief questions, with its headline figures?
16. Taking the four answers together, which way does the evidence lean on moving the line back, and what figures sit behind that lean?

Questions are numbered in the order they were agreed: 12, 13 and 14 were added after the team's review of the spec, 15 was added later at the Design Lead's request, 16 was added to give the stakeholder a plain recommendation, and questions 1 to 11 keep their numbers.

## Metric definitions

Rules that apply to every metric:

- **Games in scope:** `season_type` is `Regular Season` or `Playoffs`, and the season is 1985–86 through 2022–23.
- **Season:** the last four characters of `season_id` give the year the season started (`22022` is the 2022–23 regular season). The date is not used, because the 2019–20 season ran until October 2020.
- **Both teams count:** each game is one row with a `_home` and an `_away` column for every figure. League figures add the two; team figures take a team's home games and its away games together.
- **Team:** a franchise, by `team_id_home` / `team_id_away`.

| Metric | Formula | Granularity | Filters | Source |
|---|---|---|---|---|
| Three-point share of shots | Three-point attempts ÷ all field-goal attempts, both teams added | One row per season (questions 1, 3); one row per season and season type (question 9) | Games in scope | `game`: `fg3a_home`, `fg3a_away`, `fga_home`, `fga_away`, `season_id`, `season_type` |
| Pooled three-point share of shots | Three-point attempts ÷ all field-goal attempts, both teams added, with the attempts of every game in the selected seasons added first and then divided (not an average of the season shares) | One row per season type over the selected seasons (question 15) | Games in scope, in the selected seasons | `game`: `fg3a_home`, `fg3a_away`, `fga_home`, `fga_away`, `season_id`, `season_type` |
| Three-point attempts per team per game | Three-point attempts, both teams added ÷ (2 × number of games) | One row per season | Games in scope | `game`: `fg3a_home`, `fg3a_away`, `game_id`, `season_id` |
| Three-point accuracy | Three-pointers made ÷ three-point attempts, both teams added | One row per season (question 2); one row per season and season type (question 9) | Games in scope | `game`: `fg3m_home`, `fg3m_away`, `fg3a_home`, `fg3a_away`, `season_id`, `season_type` |
| Share of points from three-pointers | 3 × three-pointers made ÷ points scored, both teams added | One row per season | Games in scope | `game`: `fg3m_home`, `fg3m_away`, `pts_home`, `pts_away`, `season_id` |
| Shorter-line comparison | Three-point share of shots, pooled over all games in each period. Each period is missing the playoff games of one season (1993–94 before, 1995–96 during, 1999–00 after); the pooled figures use every game that is in the data | One row per period: before (1991–92 to 1993–94), during (1994–95 to 1996–97), after (1997–98 to 1999–00) | Games in scope, in those nine seasons | Same as three-point share of shots |
| Team three-point accuracy | A team's three-pointers made ÷ its three-point attempts, home and away games together | One row per team and season | Regular season only | `game`: `team_id_home`, `team_id_away`, `fg3m_home`, `fg3m_away`, `fg3a_home`, `fg3a_away`, `season_id` |
| Team three-point attempts per game | A team's three-point attempts ÷ its games played, home and away together | One row per team and season | Regular season only | `game`: `team_id_home`, `team_id_away`, `fg3a_home`, `fg3a_away`, `season_id` |
| Top five teams | The five teams ranked highest in a season on team three-point accuracy, and separately on team three-point attempts per game. Ties: on accuracy, the team with more attempts ranks higher; on attempts per game, the team with higher accuracy; then the lower team id | Five teams per season, per measure | Regular season only | The two team metrics above; names from `team_name_home`, `team_name_away` |
| Win share, top five and the rest | Games won ÷ games played, pooled over the teams in the group | One row per season, per measure (accuracy, volume), per group (top five, rest of the league) | Regular season only | `game`: `wl_home`, `wl_away`, plus the top five teams |
| Bottom five teams | The five teams ranked lowest in a season on the same two rankings that give the top five | Five teams per season, per measure | Regular season only | Same as top five teams |
| Win share, bottom five | Games won ÷ games played, pooled over the bottom five teams | One row per season, per measure (accuracy, volume) | Regular season only | `game`: `wl_home`, `wl_away`, plus the bottom five teams |
| Share of wins that were lopsided, top five and the rest | A group's wins by 20 points or more ÷ all of that group's wins | One row per season, per measure (accuracy, volume), per group (top five, rest of the league) | Regular season only | `game`: `wl_home`, `wl_away`, `pts_home`, `pts_away`, plus the top five teams |
| Bottom-line figures | The figures already defined in this table, taken at fixed points: the first and latest seasons (1985–86 and 2022–23) and the last ten seasons (2013–14 to 2022–23) | One row per brief question | As each figure defines | As each figure defines |
| Evidence lean | One comparison for each brief question, taken at fixed points like the bottom-line figures, each pointing toward moving the line back or toward leaving it. **A:** toward moving if the three-point share of shots in 2022–23 is higher than in 2017–18, five seasons earlier (regular-season and playoff games together, as in question 1). **B:** toward moving if in 2022–23 the top five teams by three-point accuracy won a higher share of their games than the rest of the league and the bottom five won less than half. **C:** toward moving if the share of games won by 20 points or more is higher in 2022–23 than in 1985–86 and higher in the 6-or-more gap band than in the 0-to-2 band. **D:** toward moving if over 2013–14 to 2022–23 the playoff three-point share of shots is higher than the regular-season share and the team that made more three-pointers won a higher share of playoff games than of regular-season games. A tie counts toward leaving it. **Lean:** 3 or 4 of the four toward moving, "leans toward moving the line back"; 3 or 4 toward leaving, "leans toward leaving it"; 2 and 2, "no clear lean" | One lean, from four comparisons | Games in scope; regular season only for B | The figures already defined in this table |
| Win share of the team that made more three-pointers | Games won by the team with more three-pointers made ÷ games where the two teams made different numbers | One row per season (question 6); one row per season type over the selected seasons (question 10) | Games in scope; games with equal three-pointers made left out | `game`: `fg3m_home`, `fg3m_away`, `pts_home`, `pts_away`, `season_id`, `season_type` |
| Average winning margin | Average of the winner's points minus the loser's points | One row per season (question 7); one row per three-point gap band (question 8) | Games in scope | `game`: `pts_home`, `pts_away`, `season_id` |
| Share of lopsided games | Games won by 20 points or more ÷ all games | One row per season (question 7); one row per three-point gap band (question 8); one row per season type over the selected seasons (question 11) | Games in scope | `game`: `pts_home`, `pts_away`, `season_id`, `season_type` |
| Three-point gap band | The difference in three-pointers made between the two teams, grouped as 0 to 2, 3 to 5, or 6 or more | One row per band, over the whole modern era | Games in scope | `game`: `fg3m_home`, `fg3m_away` |

## Data sources

One table: `game`, one row per game with both teams. Confirmed by query on 2026-11-30: 44,909 games in scope (42,312 regular season, 2,597 playoffs), 38 seasons, 30 teams, no duplicate `game_id`, no missing value in any column below, no tied game, and `wl_home` agrees with the score in every game.

| Column | Used for |
|---|---|
| `game_id` | Counting games |
| `season_id` | The season (last four characters) |
| `season_type` | Regular season or playoffs; leaving out preseason and All-Star games |
| `team_id_home`, `team_id_away` | The franchise |
| `team_name_home`, `team_name_away` | The team's name on screen |
| `wl_home`, `wl_away` | Who won |
| `pts_home`, `pts_away` | Points, margin |
| `fga_home`, `fga_away` | All field-goal attempts |
| `fg3a_home`, `fg3a_away` | Three-point attempts |
| `fg3m_home`, `fg3m_away` | Three-pointers made |

Not used: `line_score`, `game_info`, `other_stats`, `officials` and the player and draft tables.

## Screens and interactions

Five screen sections: the bottom line first, then one per brief question, in the brief's order. Each gives its answer at a glance. Whether they are tabs, pages or one scroll is decided in `design.md`.

| Screen section | Answers | Framed questions | Filters |
|---|---|---|---|
| The bottom line (shown first) | All four brief questions | 14, 16 | None: its figures are fixed and do not move with the filters below |
| 1. How far the shift has gone | Brief question A | 1, 2, 3 | None: shows every season of the modern era |
| 2. Whether three-point shooting wins | Brief question B | 4, 5, 6, 12 | Season: one season, defaults to 2022–23 |
| 3. Whether games are more lopsided | Brief question C | 7, 8, 13 | None: shows every season of the modern era |
| 4. Whether the playoffs differ | Brief question D | 9, 10, 11, 15 | Season range: first and last season, defaults to 2013–14 to 2022–23 |

Interactions:

- **Season (section 2).** The reader picks one season of the modern era. The section lists that season's top five teams by three-point accuracy and its top five by three-point attempts per game, and its bottom five on each measure, each with its measure, games won and games played. The season-by-season answers to questions 4, 5 and 6 do not change with the filter. The 2012–13 season cannot be picked: its regular season is missing from the data. Teams are ranked on unrounded figures, so two teams can show the same one-decimal value while one is in a top-five or bottom-five list and the other is not.
- **Season range (section 4).** The reader picks a first and a last season. The answers to questions 10, 11 and 15 pool every game in that range. The season-by-season answer to question 9 does not change with the filter.
- **The bottom line.** One line per brief question: its headline figures and a one-sentence takeaway in plain words. The takeaways say what goes together with what; none says that three-pointers cause a result or prove one. **The recommendation panel** sits under the four lines: for each brief question it shows whether that question's comparison points toward moving the line back or toward leaving it, with the figures compared, then one sentence that says which way the evidence leans and that the decision is Aubrey's. Beside the lean, as background that is not counted in it, the panel shows what happened the last time the line moved: the three-point share of shots was 10.3% before the shorter line, 20.2% during it and 16.5% after the line moved back (the figures of AC-5). Its figures are fixed and do not move with either filter.
- Both filters offer a fixed list of seasons. No screen has a box for typing SQL or free text.

## Acceptance criteria

Values were read from the database on 2026-11-30. Percentages are to one decimal place.

- **AC-1** (question 1): Given the games in scope, when section 1 loads, then it shows the three-point share of shots for 37 seasons, 1985–86 to 2022–23 without 2012–13, with 3.8% in 1985–86 and 38.8% in 2022–23.
- **AC-2** (question 1): Given the games in scope, when section 1 loads, then it shows three-point attempts per team per game for the same 37 seasons, with 3.4 in 1985–86 and 34.2 in 2022–23.
- **AC-3** (question 2): Given the games in scope, when section 1 loads, then it shows three-point accuracy by season, with 28.6% in 1985–86 and 36.0% in 2022–23.
- **AC-4** (question 2): Given the games in scope, when section 1 loads, then it shows the share of points from three-pointers by season, with 2.6% in 1985–86 and 32.3% in 2022–23.
- **AC-5** (question 3): Given the nine seasons 1991–92 to 1999–00, when section 1 loads, then it shows the three-point share of shots as 10.3% before the shorter line, 20.2% during it and 16.5% after it.
- **AC-6** (question 4): Given regular-season games, when section 2 loads, then it shows by season the win share of the top five teams by three-point accuracy and of the rest of the league, with 58.5% and 48.3% in 2022–23, and 68.8% and 46.2% in 2015–16.
- **AC-7** (question 5): Given regular-season games, when section 2 loads, then it shows by season the win share of the top five teams by three-point attempts per game and of the rest of the league, with 57.1% and 48.6% in 2022–23, and 63.7% and 47.3% in 2015–16.
- **AC-8** (questions 4, 5): Given the season filter at its default, 2022–23, when section 2 loads, then it lists the top five by accuracy in this order: Philadelphia 76ers (38.7%, 54 of 82 won), Golden State Warriors (38.5%, 44 of 82), LA Clippers (38.1%, 44 of 82), Denver Nuggets (37.9%, 53 of 82), Brooklyn Nets (37.8%, 45 of 82); and the top five by attempts per game in this order: Golden State Warriors (43.2, 44 of 82), Boston Celtics (42.6, 57 of 82), Dallas Mavericks (41.0, 38 of 82), Milwaukee Bucks (40.3, 58 of 82), Utah Jazz (37.8, 37 of 82).
- **AC-9** (questions 4, 5): Given section 2, when the reader picks 2015–16, then the Golden State Warriors lead both lists (41.6% accuracy, 31.6 attempts per game, 73 of 82 won), and the season-by-season figures of AC-6, AC-7 and AC-11 do not change.
- **AC-10** (questions 4, 5): Given section 2, when the reader opens the season filter, then it offers 37 seasons and 2012–13 is not one of them.
- **AC-11** (question 6): Given the games in scope where the two teams made different numbers of three-pointers, when section 2 loads, then it shows by season the win share of the team that made more, with 42.8% in 1985–86 (685 games) and 66.9% in 2022–23 (1,223 games).
- **AC-12** (question 7): Given the games in scope, when section 3 loads, then it shows by season the average winning margin and the share of games won by 20 points or more, with 10.8 points and 12.8% in 1985–86, and 11.2 points and 15.6% in 2022–23.
- **AC-13** (question 8): Given all 44,909 games in scope, when section 3 loads, then it shows three bands by the difference in three-pointers made: 0 to 2 (22,760 games, average margin 10.4, 11.8% won by 20 or more), 3 to 5 (14,702 games, 10.9, 14.2%), and 6 or more (7,447 games, 13.8, 25.1%).
- **AC-14** (question 9): Given the 32 seasons that have both regular-season and playoff games, when section 4 loads, then it shows the three-point share of shots and three-point accuracy for each, playoffs beside regular season, with 39.3% and 35.1% in the 2022–23 playoffs against 38.7% and 36.1% in the 2022–23 regular season.
- **AC-15** (question 10): Given the season range at its default, 2013–14 to 2022–23, when section 4 loads, then the team that made more three-pointers won 67.4% of playoff games and 65.7% of regular-season games.
- **AC-16** (question 11): Given the season range at its default, when section 4 loads, then 20.0% of 838 playoff games and 16.0% of 11,979 regular-season games were won by 20 points or more.
- **AC-17** (questions 10, 11): Given section 4, when the reader sets the range to 1985–86 to 1994–95, then the team that made more three-pointers won 50.2% of playoff games and 51.6% of regular-season games, 12.8% of 643 playoff games and 15.2% of 10,496 regular-season games were won by 20 points or more, and the figures of AC-14 do not change.
- **AC-18** (questions 10, 11, 15): Given section 4, when the reader sets the range to 1993–94 only, a season whose playoff games are missing from the data, then the playoff figures are replaced by a short note that there is nothing to show, with no error and no zero.
- **AC-19** (questions 1, 2, 6, 7, 9): Given the missing 2012–13 regular season, when any section shows a figure season by season, then 2012–13 has no value and is marked as missing from the data.
- **AC-20** (all questions): Given the stakeholder's requirement, when any figure is calculated, then it counts regular-season and playoff games only: the 1,536 preseason and 37 All-Star games of these seasons are counted nowhere.
- **AC-21** (all questions): Given any section, when the reader looks for a way to change what is shown, then the only inputs are the two filters, each offering a fixed list of seasons; no screen has a box for typing text or SQL.
- **AC-22** (question 12): Given regular-season games, when section 2 loads, then it shows by season the win share of the bottom five teams by three-point accuracy, with 38.0% in 2022–23 and 45.9% in 2015–16, and of the bottom five by three-point attempts per game, with 48.8% in 2022–23 and 48.3% in 2015–16.
- **AC-23** (question 13): Given regular-season games, when section 3 loads, then it shows by season the share of wins that were by 20 points or more: for the top five by accuracy against the rest of the league, 16.7% (40 of 240 wins) against 15.4% in 2022–23, and 17.0% against 13.4% in 2015–16; for the top five by attempts per game against the rest, 17.1% against 15.3% in 2022–23, and 18.0% against 13.2% in 2015–16.
- **AC-24** (question 14): Given the games in scope, when the dashboard opens, then the bottom line is the first section and shows one line per brief question with these figures: A, the three-point share of shots, 3.8% in 1985–86 and 38.8% in 2022–23; B, the 2022–23 win share of the top five teams by accuracy, 58.5%, beside the bottom five, 38.0%; C, the share of games won by 20 points or more, 12.8% in 1985–86 and 15.6% in 2022–23; D, over 2013–14 to 2022–23, the team that made more three-pointers won 67.4% of playoff games and 65.7% of regular-season games, and three-pointers were 36.1% of playoff shots against 33.9% of regular-season shots.
- **AC-25** (question 14): Given the bottom line, when the reader changes the season filter or the season range, then no figure in the bottom line changes.
- **AC-26** (question 14): Given the bottom line, when the reader reads its four takeaways, then each is one sentence, and none contains the words "cause", "causes", "because of", "prove" or "proves".
- **AC-27** (question 12): Given the season filter, when section 2 loads, then for the selected season it also lists the bottom five teams by accuracy and the bottom five by attempts per game, each with its measure, games won and games played, using the team name from that season. At the default season, 2022–23, the bottom five by accuracy, lowest first, are Houston Rockets (32.7%, 22 of 82 won), Charlotte Hornets (33.0%, 27 of 82), Toronto Raptors (33.5%, 41 of 82), Miami Heat (34.4%, 44 of 82), San Antonio Spurs (34.5%, 22 of 82); and the bottom five by attempts per game, lowest first, are Chicago Bulls (28.9, 40 of 82), New Orleans Pelicans (30.1, 42 of 82), Atlanta Hawks (30.5, 41 of 82), Orlando Magic (31.1, 34 of 82), Los Angeles Lakers (31.2, 43 of 82).
- **AC-28** (question 15): Given the season range at its default, 2013–14 to 2022–23, when section 4 loads, then it shows the three-point share of shots pooled over every game in the range, playoffs beside regular season: three-pointers were 36.1% of playoff shots (838 games) and 33.9% of regular-season shots (11,979 games); and when the reader sets the range to 1993–94 only, the playoff figure is replaced by a short note that there is nothing to show, with no error and no zero.
- **AC-29** (question 16): Given the bottom line, when the dashboard opens, then the recommendation panel shows, for each of the four brief questions, whether its comparison points toward moving the line back or toward leaving it, with the figures compared, and one sentence saying which way the evidence leans. Question B points toward moving (top five 58.5% against the rest 48.3%, bottom five 38.0%), question C toward moving (15.6% against 12.8%; 25.1% against 11.8%), and question D toward moving (36.1% against 33.9%; 67.4% against 65.7%). The panel also shows 10.3%, 20.2% and 16.5% as the share of shots before, during and after the shorter line, outside the count of four. Question A also points toward moving (38.8% in 2022–23 against 33.8% in 2017–18, all games, 1,312 in 2017–18), so all four point toward moving and the panel says the evidence leans toward moving the line back.
- **AC-30** (question 16): Given the recommendation panel, when the reader changes the season filter or the season range, then nothing in the panel changes; and its wording contains none of "cause", "causes", "because of", "prove" or "proves" and says that the decision is Aubrey's.
- **AC-31** (question 9): Given the five seasons whose playoff games are missing from the data (1993–94, 1995–96, 1999–00, 2001–02, 2005–06), when section 4 shows the playoff figures season by season, then each of those seasons has no playoff value, no line is drawn through the gap, no zero is shown, and each is marked as playoff games missing from the data, as AC-19 marks 2012–13.

## Out of scope

- **How far to move the line.** The data records whether a shot was a three-pointer, not its distance.
- **Predictions of what would happen after a change.** The data describes the past; the 1994–95 to 1996–97 comparison is the nearest evidence.
- **A verdict beyond the evidence.** The recommendation panel says which way four fixed comparisons lean, in plain words. It does not weigh one comparison above another, predict what a change would do, or make the decision: that is Aubrey's.
- **Proof that three-pointers cause wins or lopsided games.** The dashboard shows what goes together, not what causes what; the judgement is Aubrey's.
- **Seasons before 1985–86.** Three-point attempts are not fully recorded.
- **Seasons after 2022–23.** The data ends in June 2023.
- **Preseason and All-Star games.** The stakeholder's requirement.
- **Whether games are decided by halftime.** Quarter scores cover about 88% of games and need cleaning; the final margin answers the brief's question. The dashboard does not claim to show that games are decided early.
- **Individual players.** The data holds team totals only.
- **Following a single franchise with a team picker.** It answers no framed question; a candidate for Make it yours.
- **Attendance, TV audience, referees, fouls and game length.** Not part of the four questions; TV audience is not in the data.
