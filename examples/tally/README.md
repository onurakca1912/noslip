# A worked example: tally

A 28-line command-line tool that adds up a time sheet, before and after one turn of the loop. Everything here came
out of a real run of the kit in a scratch folder; only this page was written afterwards.

**Who wrote what.** One AI session (Claude Opus 5.6, 22 December 2026) played every part: it wrote the little tool,
the owner's sentence, the order, the audit, the code, the breaker run, the repair and the records. There was no human
owner, and the kit's own rule that the writer never checks its own work was therefore **not** met: this shows the
mechanics, not the value of a second pair of eyes. The outputs of the scripts (`*-tests.txt`, `*-output.txt`,
`close-check.txt`) are copied as they were printed. No defect was planted. The session did suspect the conversion to
minutes before the breaker step; its hand-picked guesses all held, and the sweep over 200 values found the defect.

| Step | What happened | Look at |
|---|---|---|
| 0. before | `1.5h` in the sheet ends in an error; 3 tests, all green | [before/](before) |
| 1. install | 34 files added, none of the 4 existing ones changed | [after/](after) |
| 2. order | the job in one file; `order_check.py` says CLEAN | [F1.md](after/noslip/orders/F1.md) |
| 3. audit | one wrong fact in the order (line 15, really 16), corrected before the code was written | [F1-audit.md](reports/F1-audit.md) |
| 4. code | one commit on its own branch; 4 of 4 tests green in an isolated copy, 3 of 3 on the base | [F1-tests.txt](reports/F1-tests.txt) |
| 5. breaker | 4 of 200 values one minute short, without an error: `2.05h` gave 122 instead of 123 | [F1-breaker.md](reports/F1-breaker.md) |
| 6. repair | round 2 of at most 2, only the regression; sweep 0 wrong of 200, 5 of 5 tests | [F1-R2.md](after/noslip/orders/F1-R2.md) |
| 7. close | red until the ledger row and the handoff existed, then CLEAN | [close-check.txt](reports/close-check.txt) |

The ledger line that remembers it, shortened ([ledger.jsonl](after/noslip/ledger.jsonl)):

    "item": "F1", "result": "R2", "r2_owner": "code-chat", "error_class": "float-truncation"

The end of [close-check.txt](reports/close-check.txt) shows what that line is for. In a throwaway copy a second,
made-up row with the same error class was added, and the close check turned red until a guard script for
`float-truncation` exists.

What the loop left open is written down too: `1.33h` is not a whole number of minutes, so whether to round or refuse
it is a question for the owner ([ROADMAP.md](after/noslip/ROADMAP.md), F2), and nobody has tried a real time sheet
yet ([TRIAL_DEBT.md](after/noslip/TRIAL_DEBT.md)).

`after/` leaves out `noslip/guards/`, `noslip/procedures/`, `noslip/agents/` and `.claude/`: they are copies of what is
in [kit/](../../kit) and [adapters/](../../adapters), with the Python command filled in. The commit hashes in the
records belong to the scratch repository and do not exist here.
