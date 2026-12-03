# Data review

Data Lead: Adan Urizar. Database: `courtside`, table `game`. Every query was read-only, and nothing in the database was changed.

This file records what the data can and can't answer, so the spec and the tests rest on checked numbers. The SQL for each check is in section 8, so anyone can re-run it.

## When each check was run

| Check | Date run |
|---|---|
| Earlier exploration (section 6) | 2026-11-26 |
| Three-point coverage, missing seasons, zero attempts, the 1997-98 game (sections 1-3) | 2026-11-30 |
| Shorter-line seasons, AC-28 values, 2017-18 share of shots (sections 4-5) | 2026-12-02 (shorter-line table re-run in full the same day) |

## Short version

- Three-point attempts and makes are filled in for **every game from 1985-86 to 2022-23**, regular season and playoffs. The spec's start date works.
- **Six seasons are missing** from the `game` table: the 2012-13 regular season, and the playoffs for 1993-94, 1995-96, 1999-00, 2001-02 and 2005-06.
- **No impossible values.** No game has more three-pointers made than attempted.
- **No game is left out of any figure.** 484 team-games have zero three-point attempts, almost all before 1992. They're real games, and they count like every other game.
- **The shorter-line seasons (1994-95 to 1996-97) show up clearly** in the data: attempts jumped when the line moved in and fell when it moved back.

## 1. Three-point coverage, 1985-86 to 2022-23

A game counts only if attempts and makes are filled in for both teams.

| | Result |
|---|---|
| Regular season | 100% of games, every season |
| Playoffs | 100% of games, every season that has playoff games |
| Duplicate games | None |

## 2. Missing seasons

| Season | What's missing |
|---|---|
| 2012-13 | Regular season (its 85 playoff games are present) |
| 1993-94 | Playoffs |
| 1995-96 | Playoffs |
| 1999-00 | Playoffs |
| 2001-02 | Playoffs |
| 2005-06 | Playoffs |

I checked 2012-13 two ways: its games aren't filed under a different season code, they're just not in the table.

That leaves 37 seasons with a regular season, and 32 seasons with both a regular season and playoffs.

Short seasons that are real, not missing data: 1998-99 (725 games, lockout), 2011-12 (990, lockout), 2019-20 (1,059, COVID), 2020-21 (1,080, COVID).

**What it means for the dashboard:**

- **2012-13:** AC-19 covers it. Every season-by-season figure leaves it out and marks it as missing from the data.
- **The five missing playoff seasons:** question 9 says seasons with no playoff games are skipped, and AC-18 covers the range filter set to 1993-94 only. But no criterion says how the season-by-season playoff chart shows those five seasons. That's a spec gap, raised with the Spec Lead.

## 3. Zero attempts and bad values

| Check | Result |
|---|---|
| Games where a team made more threes than it attempted | 0 |
| Games where a team took zero three-point attempts | 467 games (484 team-games) |

Zero-attempt games by season: 1985-86 had 173 regular-season games, falling every year to 4 in 1992-93 and 5 in 1993-94. After that there is one, in 1997-98.

**The 1997-98 game:** Philadelphia 76ers 87, Milwaukee Bucks 80, March 4, 1998. Philadelphia went 0-0 from three. The score adds up exactly from the shooting lines (34 field goals × 2 + 19 free throws = 87), so no three-pointer is missing from the record. It's a real game.

**What it means for the dashboard:** no game is left out. Percentages come from season totals, so zero-attempt games need no special handling. Never average game-by-game percentages.

Why this matters: a zero-attempt game adds nothing to three-pointers made or attempted, so it doesn't change three-point accuracy. But it does add field-goal attempts and a game played, so it does change three-point share of shots and attempts per team per game. Leaving those games out would raise the early-season figures, and AC-1 (3.8% in 1985-86) and AC-2 (3.4) would stop matching.

## 4. The shorter-line seasons

The league moved the three-point line closer for 1994-95 to 1996-97, then moved it back for 1997-98. The database doesn't record the rule change itself; those dates come from league history.

Regular season only. Accuracy and share of shots come from season totals.

| Season | Games | Attempts per team per game | Makes per team per game | Accuracy | Share of all shots | Note |
|---|---|---|---|---|---|---|
| 1990-91 | 1,107 | 7.1 | 2.3 | 32.0% | 8.2% | |
| 1991-92 | 1,107 | 7.6 | 2.5 | 33.1% | 8.7% | |
| 1992-93 | 1,107 | 9.0 | 3.0 | 33.6% | 10.4% | |
| 1993-94 | 1,107 | 9.9 | 3.3 | 33.3% | 11.7% | Last season before the shorter line |
| 1994-95 | 1,107 | 15.3 | 5.5 | 35.9% | 18.8% | Line moved in: attempts up about 55% in one season |
| 1995-96 | 1,189 | 16.0 | 5.9 | 36.7% | 20.0% | |
| 1996-97 | 1,189 | 16.8 | 6.0 | 36.0% | 21.2% | Peak attempts and share |
| 1997-98 | 1,189 | 12.7 | 4.4 | 34.6% | 15.9% | Line moved back out |
| 1998-99 | 725 | 13.2 | 4.5 | 33.9% | 16.8% | Lockout season |
| 1999-00 | 1,189 | 13.7 | 4.8 | 35.3% | 16.7% | |
| 2000-01 | 1,189 | 13.7 | 4.8 | 35.4% | 17.0% | |
| 2001-02 | 1,189 | 14.7 | 5.2 | 35.4% | 18.1% | |

Accuracy rose with the shorter line too, peaking at 36.7% in 1995-96, so moving the line in made threes both more common and easier.

The spec's pooled figures for the same period (AC-5): 10.3% of shots were threes before the shorter line, 20.2% during it and 16.5% after it.

**Playoff gaps inside the comparison.** Each of AC-5's three periods is missing one playoff season: 1993-94 in "before", 1995-96 in "during" and 1999-00 in "after". The gaps are small and fall evenly, one per period, so they shouldn't tilt the comparison, but the pooled figures are built from two playoff seasons per period, not three.

**What it means for the dashboard:** the three shorter-line seasons need a label on every trend chart. Without it, the spike looks like teams suddenly choosing to shoot more threes.

## 5. Spec values I filled in

**AC-28** (pooled over 2013-14 to 2022-23, every game, not an average of seasons):

| Season type | Games | Three-point attempts | All shot attempts | Three-point share |
|---|---|---|---|---|
| Playoffs | 838 | 51,089 | 141,623 | 36.1% |
| Regular season | 11,979 | 701,628 | 2,072,110 | 33.9% |

The game counts match AC-16.

**2017-18 three-point share of shots**, asked for by the Spec Lead:

| 2017-18 | Games | Three-point attempts | All shot attempts | Three-point share |
|---|---|---|---|---|
| Regular season and playoffs together | 1,312 | 76,245 | 225,523 | 33.8% |
| Regular season only | 1,230 | 71,339 | 211,707 | 33.7% |
| Playoffs only | 82 | 4,906 | 13,816 | 35.5% |

**Still open:** AC-27, the bottom-five teams for 2022-23.

## 6. Earlier exploration (before the brief was chosen)

These checks shaped the choice of topic. They aren't used in the dashboard.

- **Attendance** is not usable. It's recorded for 88.0% of home games since 1996-97, but the figures are reported sellouts, not real crowds: every recorded Lakers home game in 2018-19 shows exactly 18,997.
- **Home win share**, regular season: 59.0% from 1996-97 to 2022-23. It fell to 55.1% in 2019-20, 54.4% in 2020-21 and 54.4% in 2021-22, then came back to 58.0% in 2022-23.
- **Free throws and fouls**, 2015-16 to 2022-23: home teams averaged 0.68 more free throw attempts and 0.46 fewer fouls a game than away teams.
- **Rest**, since 2010-11: home teams won 60.6% of games when they had more rest than the away team, 56.7% with equal rest and 54.9% with less.
- **`other_stats`** has lead changes and times tied for 84.1% of regular-season games since 1996-97.

## 7. Numbers to turn into reconciliation tests

- 37 seasons shown season by season, with 2012-13 marked missing
- 32 seasons with both regular-season and playoff games (AC-14)
- No game where three-pointers made exceed three-pointers attempted
- No game left out of any figure: zero-attempt games count in every total
- The six missing seasons listed in section 2
- AC-28: 36.1% playoffs (838 games), 33.9% regular season (11,979 games)

## 8. SQL to re-run each check

Every query is read-only. They use the spec's rules: the season is the last four characters of `season_id`, and only regular-season and playoff games count.

**Coverage and missing seasons (sections 1 and 2).** A season or season type with no row in the result is missing from the table.

```sql
SELECT CAST(RIGHT(season_id, 4) AS int) AS season,
       season_type,
       COUNT(*) AS games,
       COUNT(*) FILTER (WHERE fg3a_home IS NOT NULL AND fg3a_away IS NOT NULL
                          AND fg3m_home IS NOT NULL AND fg3m_away IS NOT NULL) AS games_filled
FROM game
WHERE season_type IN ('Regular Season', 'Playoffs')
  AND CAST(RIGHT(season_id, 4) AS int) BETWEEN 1985 AND 2022
GROUP BY 1, 2
ORDER BY 1, 2;
```

**Zero attempts and impossible values (section 3).**

```sql
SELECT CAST(RIGHT(season_id, 4) AS int) AS season,
       season_type,
       COUNT(*) FILTER (WHERE fg3a_home = 0 OR fg3a_away = 0) AS games_with_zero_attempts,
       SUM((fg3a_home = 0)::int + (fg3a_away = 0)::int) AS team_games_with_zero_attempts,
       COUNT(*) FILTER (WHERE fg3m_home > fg3a_home OR fg3m_away > fg3a_away) AS makes_over_attempts
FROM game
WHERE season_type IN ('Regular Season', 'Playoffs')
  AND CAST(RIGHT(season_id, 4) AS int) BETWEEN 1985 AND 2022
GROUP BY 1, 2
ORDER BY 1, 2;
```

**The 1997-98 game (section 3).**

```sql
SELECT game_date,
       team_name_home, pts_home, fgm_home, fga_home, fg3m_home, fg3a_home, ftm_home, fta_home,
       team_name_away, pts_away, fgm_away, fga_away, fg3m_away, fg3a_away, ftm_away, fta_away
FROM game
WHERE season_id = '21997'
  AND (fg3a_home = 0 OR fg3a_away = 0);
```

**Shorter-line seasons (section 4).**

```sql
SELECT CAST(RIGHT(season_id, 4) AS int) AS season,
       COUNT(*) AS games,
       ROUND((SUM(fg3a_home + fg3a_away) / (2.0 * COUNT(*)))::numeric, 1) AS attempts_per_team_game,
       ROUND((SUM(fg3m_home + fg3m_away) / (2.0 * COUNT(*)))::numeric, 1) AS makes_per_team_game,
       ROUND((100.0 * SUM(fg3m_home + fg3m_away) / SUM(fg3a_home + fg3a_away))::numeric, 1) AS accuracy_pct,
       ROUND((100.0 * SUM(fg3a_home + fg3a_away) / SUM(fga_home + fga_away))::numeric, 1) AS share_of_shots_pct
FROM game
WHERE season_type = 'Regular Season'
  AND CAST(RIGHT(season_id, 4) AS int) BETWEEN 1990 AND 2001
GROUP BY 1
ORDER BY 1;
```

**AC-28 (section 5).** For 2017-18, change the range to `= 2017`.

```sql
SELECT season_type,
       COUNT(*) AS games,
       SUM(fg3a_home + fg3a_away) AS three_point_attempts,
       SUM(fga_home + fga_away) AS all_shot_attempts,
       ROUND((100.0 * SUM(fg3a_home + fg3a_away) / SUM(fga_home + fga_away))::numeric, 1) AS share_pct
FROM game
WHERE season_type IN ('Regular Season', 'Playoffs')
  AND CAST(RIGHT(season_id, 4) AS int) BETWEEN 2013 AND 2022
GROUP BY season_type;
```
