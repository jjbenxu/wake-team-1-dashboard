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

"Best" is measured two ways, kept separate: accuracy (the share of a team's three-point attempts that go in) and volume (three-point attempts per game). On each measure, the best teams are the top five of that season. A team is a franchise, tracked by team id, so a franchise that moved or changed its name stays one team. Questions 4 and 5 count regular-season games only, because every team plays about the same number of them.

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

## Data sources

## Screens and interactions

## Acceptance criteria

## Out of scope
