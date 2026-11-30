# Dashboard spec

Source brief: `briefs/stakeholder-email.md`

## Stakeholder and decision

**Reader:** Aubrey Lamar, Head of League Operations, Courtside Basketball. Aubrey is the only reader the dashboard is designed for.

**When it is used:** Aubrey opens it while preparing for the annual rules review on June 18, and has limited time in front of the committee, so each screen must give its answer at a glance.

**Decision:** one decision: whether to recommend for or against moving the three-point line back, to the competition committee. How far to move the line is not part of it: the data records whether a shot was a three-pointer, not its distance.

## Framed questions

"The modern era" is the 1985–86 season through the 2022–23 season, 38 seasons, counting regular-season and playoff games only. 1985–86 is the first season in which every game records three-point attempts. Two gaps in the data sit inside it: the 2012–13 regular season is missing (only its 85 playoff games are present), and five seasons have no playoff games (1993–94, 1995–96, 1999–00, 2001–02, 2005–06).

**Brief question A: how has shot selection shifted over the modern era?**

1. In each season of the modern era, what share of all shots taken were three-pointers, and how many three-pointers did a team attempt per game?
2. In each season, what share of three-point attempts went in, and what share of all points came from three-pointers?
3. How did the three-point share of shots change in the seasons just before, during and after the league's shorter line of 1994–95 to 1996–97? (The dates of the shorter line come from league history, not from the database; the spec treats them as fixed.)

**Brief question B: do the best three-point shooting teams win more?**

"Best" is measured two ways, kept separate: accuracy (the share of a team's three-point attempts that go in) and volume (three-point attempts per game). On each measure, the best teams are the top five of that season. A team is a franchise, tracked by team id, so a franchise that moved or changed its name stays one team. Questions 4 and 5 count regular-season games only, because every team plays about the same number of them. "The selected season" is one season the reader picks with a filter; it defaults to 2022–23, and the screen names that season's top five teams on each measure.

4. In each season, what share of their games did the top five teams by three-point accuracy win, compared with the rest of the league?
5. In each season, what share of their games did the top five teams by three-point attempts per game win, compared with the rest of the league?
6. In each season, in what share of games did the team that made more three-pointers win? (Regular-season and playoff games; games where both teams made the same number are left out.)

**Brief question C: are strong three-point teams making games more lopsided?**

A lopsided game is one won by 20 points or more.

7. In each season, what was the average winning margin, and what share of games were won by 20 points or more?
8. Across the modern era, how does the final margin grow as one team out-makes the other from three: by 0 to 2 three-pointers, 3 to 5, or 6 or more?

**Brief question D: does any of this look different in the playoffs than in the regular season?**

"The selected seasons" is a range of seasons the reader picks with a filter. It defaults to the last ten seasons in the data, 2013–14 to 2022–23. A range is used because one postseason has only about 80 games.

9. In each season, how did the three-point share of shots and three-point accuracy in the playoffs compare with the regular season? (Seasons with no playoff games in the data are skipped.)
10. Over the selected seasons, in what share of games did the team that made more three-pointers win, in the playoffs compared with the regular season?
11. Over the selected seasons, what share of games were won by 20 points or more, in the playoffs compared with the regular season?

## Metric definitions

Rules that apply to every metric:

- **Games in scope:** `season_type` is `Regular Season` or `Playoffs`, and the season is 1985–86 through 2022–23.
- **Season:** the last four characters of `season_id` give the year the season started (`22022` is the 2022–23 regular season). The date is not used, because the 2019–20 season ran until October 2020.
- **Both teams count:** each game is one row with a `_home` and an `_away` column for every figure. League figures add the two; team figures take a team's home games and its away games together.
- **Team:** a franchise, by `team_id_home` / `team_id_away`.

| Metric | Formula | Granularity | Filters | Source |
|---|---|---|---|---|
| Three-point share of shots | Three-point attempts ÷ all field-goal attempts, both teams added | One row per season (questions 1, 3); one row per season and season type (question 9) | Games in scope | `game`: `fg3a_home`, `fg3a_away`, `fga_home`, `fga_away`, `season_id`, `season_type` |
| Three-point attempts per team per game | Three-point attempts, both teams added ÷ (2 × number of games) | One row per season | Games in scope | `game`: `fg3a_home`, `fg3a_away`, `game_id`, `season_id` |
| Three-point accuracy | Three-pointers made ÷ three-point attempts, both teams added | One row per season (question 2); one row per season and season type (question 9) | Games in scope | `game`: `fg3m_home`, `fg3m_away`, `fg3a_home`, `fg3a_away`, `season_id`, `season_type` |
| Share of points from three-pointers | 3 × three-pointers made ÷ points scored, both teams added | One row per season | Games in scope | `game`: `fg3m_home`, `fg3m_away`, `pts_home`, `pts_away`, `season_id` |
| Shorter-line comparison | Three-point share of shots, pooled over all games in each period | One row per period: before (1991–92 to 1993–94), during (1994–95 to 1996–97), after (1997–98 to 1999–00) | Games in scope, in those nine seasons | Same as three-point share of shots |
| Team three-point accuracy | A team's three-pointers made ÷ its three-point attempts, home and away games together | One row per team and season | Regular season only | `game`: `team_id_home`, `team_id_away`, `fg3m_home`, `fg3m_away`, `fg3a_home`, `fg3a_away`, `season_id` |
| Team three-point attempts per game | A team's three-point attempts ÷ its games played, home and away together | One row per team and season | Regular season only | `game`: `team_id_home`, `team_id_away`, `fg3a_home`, `fg3a_away`, `season_id` |
| Top five teams | The five teams ranked highest in a season on team three-point accuracy, and separately on team three-point attempts per game. Ties: on accuracy, the team with more attempts ranks higher; on attempts per game, the team with higher accuracy; then the lower team id | Five teams per season, per measure | Regular season only | The two team metrics above; names from `team_name_home`, `team_name_away` |
| Win share, top five and the rest | Games won ÷ games played, pooled over the teams in the group | One row per season, per measure (accuracy, volume), per group (top five, rest of the league) | Regular season only | `game`: `wl_home`, `wl_away`, plus the top five teams |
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

Four screen sections, one per brief question, in the brief's order. Each gives its answer at a glance. Whether they are tabs, pages or one scroll is decided in `design.md`.

| Screen section | Answers | Framed questions | Filters |
|---|---|---|---|
| 1. How far the shift has gone | Brief question A | 1, 2, 3 | None: shows every season of the modern era |
| 2. Whether three-point shooting wins | Brief question B | 4, 5, 6 | Season: one season, defaults to 2022–23 |
| 3. Whether games are more lopsided | Brief question C | 7, 8 | None: shows every season of the modern era |
| 4. Whether the playoffs differ | Brief question D | 9, 10, 11 | Season range: first and last season, defaults to 2013–14 to 2022–23 |

Interactions:

- **Season (section 2).** The reader picks one season of the modern era. The section lists that season's top five teams by three-point accuracy and its top five by three-point attempts per game, each with its measure, games won and games played. The season-by-season answers to questions 4, 5 and 6 do not change with the filter. The 2012–13 season cannot be picked: its regular season is missing from the data.
- **Season range (section 4).** The reader picks a first and a last season. The answers to questions 10 and 11 pool every game in that range. The season-by-season answer to question 9 does not change with the filter.
- Both filters offer a fixed list of seasons. No screen has a box for typing SQL or free text.

## Acceptance criteria

## Out of scope
