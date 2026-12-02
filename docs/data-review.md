# Data review

Data Lead: Adan Urizar. Database: `courtside`. Every query was read-only, and nothing in the database was changed.

This file records what the data can and can't answer, so the spec and the tests rest on checked numbers.

## Short version

- Three-point attempts and makes are filled in for **every game from 1985-86 to 2022-23**, regular season and playoffs. The spec's start date works.
- **Six seasons are missing** from the `game` table: the 2012-13 regular season, and the playoffs for 1993-94, 1995-96, 1999-00, 2001-02 and 2005-06.
- **No impossible values.** No game has more three-pointers made than attempted.
- **484 team-games have zero three-point attempts**, almost all before 1992. They're real games, not errors, but they can't produce a three-point percentage.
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

Short seasons that are real, not missing data: 1998-99 (725 games, lockout), 2011-12 (990, lockout), 2019-20 (1,059, COVID), 2020-21 (1,080, COVID).

**What it means for the dashboard:** season-by-season charts show a visible break at each gap, never a line drawn straight through it (spec AC-18, AC-19). The 1995-96 playoff gap sits inside the shorter-line window.

## 3. Zero attempts and bad values

| Check | Result |
|---|---|
| Games where a team made more threes than it attempted | 0 |
| Games where a team took zero three-point attempts | 467 games (484 team-games) |

Zero-attempt games by season: 1985-86 had 173 regular-season games, falling every year to 4 in 1992-93 and 5 in 1993-94. After that there is one, in 1997-98.

**The 1997-98 game:** Philadelphia 76ers 87, Milwaukee Bucks 80, March 4, 1998. Philadelphia went 0-0 from three. The score adds up exactly from the shooting lines (34 field goals × 2 + 19 free throws = 87), so no three-pointer is missing from the record. It's a real game.

**What it means for the dashboard:** a three-point percentage divides makes by attempts, so these 484 team-games have none. The database stores a blank, not 0%. Recommendation: leave them out of percentage figures, and compute percentages from season totals (made ÷ attempted), which is how the league reports it and how the spec defines it.

## 4. The shorter-line seasons

The league moved the three-point line closer for 1994-95 to 1996-97, then moved it back for 1997-98. The database doesn't record the rule change itself; those dates come from league history.

Regular season, three-point attempts per team per game:

| Season | Attempts per team per game | Note |
|---|---|---|
| 1990-91 | 7.1 | |
| 1991-92 | 7.6 | |
| 1992-93 | 9.0 | |
| 1993-94 | 9.9 | Last season before the shorter line |
| 1994-95 | 15.3 | Line moved in: up about 55% in one season |
| 1996-97 | 16.8 | Peak: 21% of all shots |
| 1997-98 | 12.7 | Line moved back out |

The spec's pooled figures for the same period (AC-5): 10.3% of shots were threes before the shorter line, 20.2% during it and 16.5% after it.

**What it means for the dashboard:** these three seasons need a label on every trend chart. Without it, the spike looks like teams suddenly choosing to shoot more threes.

## 5. Spec values I filled in

**AC-28** (pooled over 2013-14 to 2022-23, every game, not an average of seasons):

| Season type | Games | Three-point attempts | All shot attempts | Three-point share |
|---|---|---|---|---|
| Playoffs | 838 | 51,089 | 141,623 | 36.1% |
| Regular season | 11,979 | 701,628 | 2,072,110 | 33.9% |

The game counts match AC-16.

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
- No game where three-pointers made exceed three-pointers attempted
- 484 team-games with zero three-point attempts, all left out of percentage figures
- The six missing seasons listed in section 2
- AC-28: 36.1% playoffs (838 games), 33.9% regular season (11,979 games)
