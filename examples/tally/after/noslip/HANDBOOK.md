# Handbook — tally

> What you learned about running an AI team on this project. Every lesson comes from a real event of that day and
> stays under half a page (about 2,500 characters). Form: what happened · why · what the field calls it · how the
> kit handles it · one sentence to remember · one "Tell it back to me" question. Answer it in your own words; it
> is not graded, it only shows what has not settled yet.

<!-- For agents: append "## Lesson <n> — <title> (<YYYY-MM-DD>)" sections, text in the owner's language. Last line
of each lesson: "Class: <error_class or ->" so the ladder in mechanisms.md can count repeats. -->

## Lesson 1 — green tests, wrong total (2026-12-22)

What happened: 4 of 4 tests were green and "2.05h" still counted one minute short. Why: the computer stores 2.05 as
a number slightly below it, and the code cut the rest off instead of rounding. The field calls it floating-point
truncation. How the kit handles it: someone other than the writer tries inputs the writer did not think of, on the
new and on the old code. To remember: a test shows what its writer thought of. Tell it back to me: why did the
three tests with 1.5h and 0.25h not notice?

Class: float-truncation
