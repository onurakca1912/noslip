VERDICT: BROKEN (1 regression)

Candidate 7b37803, base main. Driver: F1-breaker-driver.py, output: F1-breaker-output.txt.

| # | Input | Expected | Candidate | Base | |
|---|---|---|---|---|---|
| 1 | 1.15h, 2.3h, 0.1h, 4.35h, 1.5h 15m | 69, 138, 6, 261, 105 | as expected | refused | OK |
| 2 | 1h 30m | 90 | 90 | 90 | OK |
| 3 | 1.h, 1.5m, -1.5h, 1.5.5h | refused | refused | refused | OK |
| 4 | every x.xxh up to 10 hours that is a whole number of minutes (200 inputs) | 0 wrong | 4 wrong: 2.05h = 122 (123), 4.10h = 245 (246), 8.20h = 491 (492), 8.45h = 506 (507) | 0 wrong, refused | REGRESSION |
| 5 | 1.33h, 0.01h | unclear: 79.8 and 0.6 minutes | 79 and 0 | refused | unclear |
| 6 | .5h, 1,5h | unclear | refused | refused | unclear |

Row 4 blocks the merge: the base said "error", the candidate gives a wrong total and says nothing, which is on the
owner's never list. The five inputs picked by hand (row 1) all held; only the sweep found it.

Round 2, candidate 8885f9b, same driver, output: F1-R2-breaker-output.txt.
VERDICT: HELD. Sweep 0 wrong of 200; all rows above as expected. 1.33h now gives 80 (nearest minute) and stays
"unclear": item F2 in the roadmap. The new test fails on the round 1 code (5 tests, 1 failure) and passes on round 2.
