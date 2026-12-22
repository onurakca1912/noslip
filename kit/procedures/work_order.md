# Writing a work order

Read before you hand a job to a code chat. One job = one file in `noslip/orders/<CODE>.md`; a new round gets a
new file (`<CODE>-R2.md`), an existing order file is never overwritten.

## Before you write (answer each in one line, in the order file's [CONTEXT] if it matters)

1. Is the item still open? (box not ticked, no `fix(<CODE>)` commit on main)
2. Every "X is missing / X exists / X is on main" claim: measured from the code or git, not from memory.
3. Root cause measured (file:line + command output)? If not: write it as HYPOTHESIS, or run a measurement
   round first (an order whose output is a report, not code).
4. Does a running code chat touch the same files? Then wait, or write the boundary into [DO NOT].
5. Is there an earlier decision on this topic? Search `noslip/DECISIONS.md` and `git log --grep`.
6. A NEW component (parser, heuristic, protocol, driver)? Search for an existing open-source tool first and
   write one line: "candidate X tried, lost by …" or "no candidate found".
7. The "good enough" criterion in numbers, before any code (it goes into [DONE WHEN]).
8. Unattended start? Run every command, path and copy the order names once yourself.

## Skeleton

The first two lines are metadata the guards read; the rest is the order. Write it in English; the owner's
sentences and test sentences stay verbatim in the language they were said in.

    Work order <CODE> — <title, at most 8 words>
    Model: <versioned model name> · Effort: <low|medium|high> · Tier: <small|medium|large> — <one-sentence reason>

    YOU ARE THE CODE CHAT. This order is complete: finish it in one go without asking. The owner does not write code.

    [CONTEXT] the symptom, the owner's own sentence (quoted), answers to the pre-checks that matter. Work in your
    own worktree beside the project, never in the main folder: git worktree add ../<project>-<CODE> -b job/<CODE> <main>
    [ROOT CAUSE] measured: <file:line + output>   — or —   HYPOTHESIS: <claim> + the cheapest measurement that
    would refute it; measure it first and stop if it is refuted.
    [DO] numbered, one thing each. Commit subject: <type>(<CODE>): <what> (type: feat, fix, test, docs …).
    [DO NOT] known traps, scope limit, files of parallel chats. Do not weaken, skip or xfail a test. Do not run
    the full suite in the main folder. Do not push.
    [TEST] the related tests; old tests that reference the changed symbol (grep); acceptance sentences verbatim.
    Test in your worktree this way: commit, then {{PYTHON}} noslip/guards/isolated_run.py HEAD --base <main>
    [DONE WHEN] the good-enough criterion in numbers; "round 1 of at most 2".
    [REPORT] first line: <CODE> and the commit hash. Then: what was done (item by item) · tests run with counts ·
    Could not verify. The whole report is your last message; nothing after it.

    DO NOT PUSH.

For new work (no bug), [ROOT CAUSE] holds the measured starting point: "measured: <what exists now, and the
command that shows it>".

`{{PYTHON}} noslip/guards/order_check.py noslip/orders/<CODE>.md` must say CLEAN. Then the auditor checks every fact
(`noslip/agents/auditor.md`, mode ORDER CHECK). Fix what it marks WRONG; turn what it marks UNRECORDED into
HYPOTHESIS. Commit the order file with the records (it is the record of what was asked), then start the code
chat. In the kit's first trial the auditor found two wrong facts in an order the format check had passed.

## Rounds

- At most two rounds per job. Why: rounds 3 and 4 kept looking "almost there" while the time went to edge cases
  real use never hit.
- Round 2 (`<CODE>-R2`) fixes regressions only; its [CONTEXT] says "Round 2 fixes regressions only." An old
  defect found on the way becomes its own item. Why: a "cheap, same file" extra fix in a last round deleted
  legitimate output and the job could not merge.
- A third round needs the owner's OK, written as a line `OWNER-OK: <date> <their sentence>`. Otherwise stop and
  offer: accept the cost, narrow the scope, or split the job.
- Before each round, one line in [CONTEXT]: "which decision will this result change?"

## Unattended code chats

Add to [DO NOT] or [REPORT]: every single command stays under about nine minutes (split long test runs);
tests run in the foreground, never in the background; where the report file goes.

## After the job

- Verify by tier (`noslip/procedures/verification.md`); after the merge `git worktree remove ../<project>-<CODE>`.
- One ledger row when the job ends (not while it runs): `{{PYTHON}} noslip/guards/ledger.py add …`. If a mistake
  caused a second round, name its class in `--error-class`; the same class twice asks for a guard.
- Roadmap: tick the box with root · measurement · what changed · what could not be verified.
- If the owner must try it: one row in `noslip/TRIAL_DEBT.md` (path · one step · should see · should not see).
- Tell the owner (their language, short) and teach (`roles.md` "Teaching").

## Traps that cost rounds before (keep the order free of them)

- A concrete example sentence in an instruction meant for a model gets copied as a template; describe the
  behaviour instead.
- A rule described with one sample of a format gets coded literally; count the real variants first.
- A threshold alone never decides; it only triggers the next step, and the legitimate inputs on both sides of it
  go into [TEST].
- "Keep X" and "drop Y" lists in one order must not contradict each other; collide them before sending.
