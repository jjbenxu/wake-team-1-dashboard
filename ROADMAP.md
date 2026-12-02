# Roadmap

Phases in critical-path order: each one needs the one before it. Every task
is a GitHub Issue small enough to finish in one fresh session, with its
acceptance criteria and the tests that prove it.

| Phase | Goal | Issues |
|---|---|---|
| 1. Data connection | The app reads the team's database, locally and on Community Cloud | |
| 2. Data layer | Every metric in the spec has a tested function in `dashboard/metrics.py` | |
| 3. Views | Each stakeholder question has a screen section that answers it, built as `design.md` draws it | |
| 4. Filters | The interactions the spec lists work, and the numbers still reconcile | |
| 5. Polish and deploy | The app follows every rule in `design.md`; `mockup.py` is gone; the live app link is in the README | |
| 6. Make it yours | The team makes the dashboard its own, starting from a cover page; every test still passes. | |

## Critical path

<Which Issues block which; filled in from the spec.>

---

## Dashboard review

When the dashboard is finished, a Pitch Lead (or the Pitch Lead side-quest holder) runs the final review. Each fix
becomes a GitHub Issue labeled `phase-1` through `phase-6`, for the phase it
belongs to, and each review adds one line below.

<Filled in by /dashkit:review-dashboard: one line per review, "- YYYY-MM-DD: fixes in #n, #n".>

## Task draft

| # | Phase | Task | AC IDs | Tests | Depends on | Assignee | Issue |
|---|---|---|---|---|---|---|---|
| 1 | 1 | Connection, five-page skeleton and hello-world deploy | Task criteria: the app runs locally reading `courtside`; it is live on Community Cloud with the secrets in the Secrets box; the menu shows five empty pages | Tests: none new; the full suite stays green | none | adanurizar7 | #11 |
| 2 | 2 | League trends by season: share of shots, attempts per team per game, accuracy, share of points | AC-1, AC-2, AC-3, AC-4, AC-20 | `test_ac1_share_of_shots_reconciles`, `test_ac2_attempts_per_game_reconciles`, `test_ac3_accuracy_reconciles`, `test_ac4_share_of_points_reconciles`, `test_ac20_no_preseason_or_all_star` | 1 | adanurizar7 | #12 |
| 3 | 2 | Shorter-line comparison, margins by season and three-point gap bands | AC-5, AC-12, AC-13 | `test_ac5_shorter_line_periods_reconcile`, `test_ac12_margin_and_lopsided_by_season_reconcile`, `test_ac13_gap_bands_reconcile` | 1 | catherine-burke-10 | #13 |
| 4 | 2 | Team rankings: top five and bottom five by accuracy and by attempts per game, with the season's team names | AC-8, AC-9, AC-27 | `test_ac8_top_five_2022_reconciles`, `test_ac9_top_five_2015_reconciles`, `test_ac27_bottom_five_2022_reconciles` | 1 | adanurizar7 | #14 |
| 5 | 2 | Win shares by group (top five, all other teams, bottom five) and lopsided wins by group | AC-6, AC-7, AC-22, AC-23 | `test_ac6_win_share_by_accuracy_reconciles`, `test_ac7_win_share_by_attempts_reconciles`, `test_ac22_bottom_five_win_share_reconciles`, `test_ac23_lopsided_wins_by_group_reconcile` | 4 | catherine-burke-10 | #15 |
| 6 | 2 | Team with more threes, and playoffs against regular season (by season and over a season range) | AC-11, AC-14, AC-15, AC-16, AC-17 | `test_ac11_more_threes_win_share_reconciles`, `test_ac14_playoffs_vs_regular_by_season_reconciles`, `test_ac15_more_threes_by_type_default_range`, `test_ac16_lopsided_by_type_default_range`, `test_ac17_range_1985_to_1994_reconciles` | 1 | adanurizar7 | #16 |
| 7 | 3 | Screen: The bottom line | AC-24, AC-26 | `test_ac24_bottom_line_figures`, `test_ac26_takeaways_one_sentence_no_cause_words` | 2, 3, 5, 6 | Kirkkm22 | #17 |
| 8 | 3 | Screen: 1. How far the shift has gone | AC-1, AC-2, AC-3, AC-4, AC-5 | `test_ac1_section1_shows_37_seasons`, `test_ac2_section1_attempts`, `test_ac3_section1_accuracy`, `test_ac4_section1_share_of_points`, `test_ac5_section1_shorter_line_bars` | 2, 3 | Kirkkm22 | #18 |
| 9 | 3 | Screen: 2. Whether three-point shooting wins, charts and tiles | AC-6, AC-7, AC-11, AC-22 | `test_ac6_section2_accuracy_lines`, `test_ac7_section2_attempts_lines`, `test_ac11_section2_more_threes_line`, `test_ac22_section2_bottom_five_lines` | 5, 6 | JordanRiggs22 | #19 |
| 10 | 3 | Screen: 2. Team tables for the default season | AC-8, AC-27 | `test_ac8_tables_order_and_values`, `test_ac27_bottom_five_tables` | 4, 9 | JordanRiggs22 | #20 |
| 11 | 3 | Screen: 3. Whether games are more lopsided | AC-12, AC-13, AC-19, AC-23 | `test_ac12_section3_margin_and_lopsided`, `test_ac13_section3_gap_bars`, `test_ac19_2012_marked_missing`, `test_ac23_section3_lopsided_wins` | 3, 5 | JordanRiggs22 | #21 |
| 12 | 3 | Screen: 4. Whether the playoffs differ, default range | AC-14, AC-15, AC-16 | `test_ac14_section4_by_season_lines`, `test_ac15_section4_more_threes_bars`, `test_ac16_section4_lopsided_bars` | 6 | Kirkkm22 | #22 |
| 13 | 4 | Season filter on section 2 | AC-9, AC-10, AC-25 | `test_ac9_pick_2015_changes_tables_only`, `test_ac10_filter_offers_37_seasons_no_2012`, `test_ac25_bottom_line_fixed` | 7, 10 | catherine-burke-10 | #23 |
| 14 | 4 | Season range filter on section 4 | AC-17, AC-18, AC-21 | `test_ac17_range_changes_bars_not_lines`, `test_ac18_no_playoffs_shows_note`, `test_ac21_only_two_filters_no_text_input` | 12 | jjbenxu | #24 |
| 15 | 5 | Style check against `design.md`; delete `mockup.py` | Task criteria: every style rule in `design.md` holds on every screen; `mockup.py` is deleted | Tests: none new; the full suite stays green | 7 to 14 | jjbenxu | #25 |
| 16 | 5 | Final deploy and live link | Task criteria: the README's live link opens the app; the live app shows the same figures as a local run | Tests: none new; the full suite stays green | 15 | jjbenxu | #26 |
| 17 | 6 | Make it yours | Task criteria: `## Make it yours` in `design.md` on `main` says what the team made its own; the app opens on a cover page with the database's name and the stakeholder brief, word for word; the full suite passes | Any new number on screen gets a reconciliation test; the full suite stays green | 15, 16 | JordanRiggs22 | #27 |

Waiting on others: task 4 needs the Data Lead's 2022-23 bottom-five values in `spec.md` (AC-27); task 12's first tile (playoff share of shots pooled over the season range) needs a definition in `spec.md` from the Spec Lead.
