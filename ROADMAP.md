# Roadmap

Phases in critical-path order: each one needs the one before it. Every task
is a GitHub Issue small enough to finish in one fresh session, with its
acceptance criteria and the tests that prove it.

| Phase | Goal | Issues |
|---|---|---|
| 1. Data connection | The app reads the team's database, locally and on Community Cloud | #11 |
| 2. Data layer | Every metric in the spec has a tested function in `dashboard/metrics.py` | #12, #13, #14, #15, #16 |
| 3. Views | Each stakeholder question has a screen section that answers it, built as `design.md` draws it | #17, #18, #19, #20, #21, #22 |
| 4. Filters | The interactions the spec lists work, and the numbers still reconcile | #23, #24 |
| 5. Polish and deploy | The app follows every rule in `design.md`; `mockup.py` is gone; the live app link is in the README | #25, #26 |
| 6. Make it yours | The team makes the dashboard its own, starting from a cover page; every test still passes. | #27 |

## Critical path

- **#11** (connection, page skeleton, hello-world deploy) blocks every other Issue.
- **Data layer.** #12, #13, #14 and #16 can start together once #11 merges. #14 (team rankings) blocks #15 (win shares by group).
- **Views.** Each screen waits for its data: #18 (section 1) needs #12 and #13; #19 (section 2 charts) needs #15 and #16; #20 (section 2 tables) needs #14 and #19; #21 (section 3) needs #13 and #15; #22 (section 4) needs #16; #17 (the bottom line) needs #12, #13, #15 and #16.
- **Filters.** #23 (season filter) needs #17 and #20; #24 (season range) needs #22.
- **Polish and deploy.** #25 (style check, delete the mockup) needs #17 to #24; #26 (final deploy, live link) needs #25.
- **Make it yours.** #27 needs #25 and #26.

The longest chain: #11 → #14 → #15 → #19 → #20 → #23 → #25 → #26 → #27.

---

## Dashboard review

When the dashboard is finished, a Pitch Lead (or the Pitch Lead side-quest holder) runs the final review. Each fix
becomes a GitHub Issue labeled `phase-1` through `phase-6`, for the phase it
belongs to, and each review adds one line below.

<Filled in by /dashkit:review-dashboard: one line per review, "- YYYY-MM-DD: fixes in #n, #n".>
