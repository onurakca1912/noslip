# Roadmap — tally

<!-- For agents: size limit in noslip/profile.json (default 40 KB). "Order of work" holds at most 10 rows. A closed
item keeps one line here (code, date, merge hash) and its full text moves to noslip/archive/. A closed item
records: root cause · measurement · what changed · what could not be verified. Codes: F<n> repair, D<n> design or
feature. -->

## Definition of done (write the date of the owner's OK here)

- Every duration the owner really writes is added up to the exact minute or refused with an error: 0 wrong totals over the test list.

## Order of work (the orchestrator's decision; at most 10 rows)

| # | Job | Why now | Tier |
|---|---|---|---|
| 1 | F2 decide what 1.33h means | the owner's decision; needs one answer | small |

## Open items

- [ ] **F2** hours that are not whole minutes: 1.33h is 79.8 minutes; now rounded to 80 without saying so. Round, or refuse? (found by the breaker, F1)

<!-- - [ ] **F1** short title — symptom (owner's words), root cause (measured or HYPOTHESIS), done-when -->

## Current state

<!-- Existing project: the survey map. Each line with its evidence (command and result). -->
- Works: whole and decimal hours, minutes (`python -m unittest`, isolated: 5 of 5; sweep 0 wrong of 200)
- Half done:
- Broken:
- Not measured:

## Recently closed (at most 10; older ones go to noslip/archive/)

- **F1** (2026-12-22, 8885f9b) decimal hours. Root: tally.py:9 took whole numbers only. Measured: 1.5h = 90, sweep 0 wrong of 200
  after round 2 (4 wrong after round 1: the product was cut instead of rounded). Not verified: the owner's real sheet.
