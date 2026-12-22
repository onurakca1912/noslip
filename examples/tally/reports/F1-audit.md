VERDICT: FIX (1)

| # | Claim (short) | Command | Result |
|---|---|---|---|
| 1 | tally.py:9 allows only whole numbers before h | `sed -n 9p tally.py` | TRUE: `(?:(\d+)h)?` |
| 2 | "1.5h: review" ends in ValueError: not a duration: '1.5h' | `python tally.py` on a sheet with that line | TRUE |
| 3 | raised in tally.py:15 | the traceback of 2 | WRONG: line 16 (15 is the `if` before it) |
| 4 | 3 existing tests | `grep -c "def test_" test_tally.py` | TRUE: 3 |
| 5 | the owner said "I wrote 1.5h and it just crashed." | `grep -n "1.5h" noslip/answers.json` | TRUE: line 20 |
| 6 | the main branch is called main | `git branch --list` | TRUE |
