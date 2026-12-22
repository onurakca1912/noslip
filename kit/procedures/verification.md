# Verification, sized by risk

Read when a code chat says "done". A report is a claim; the result is what someone else measured.

## Two rules no tier removes

1. **No test runs in the main working folder**, not even one file. Use an isolated copy:
   `{{PYTHON}} noslip/guards/isolated_run.py <hash> --base <main>`. Why: a test run in the main folder once deleted
   production data.
2. **Done = the owner's path works.** If the change touches something the owner uses and nobody has run that
   path end to end, the merge note says "path not tried" and a row goes into `noslip/TRIAL_DEBT.md` the same
   turn. More than `max_open_trials` (default 3) open rows: no new feature work starts; repairs and
   measurements continue. Why: 99 jobs merged in one week, 7 features were never tried and one panel stayed dead
   for a day.

## Tiers

The tier is chosen when the order is written (line 2 of the order) and decides the chain. In doubt, one tier up.

| Tier | When | Chain |
|---|---|---|
| small | docs or tests only; one-file mechanical fix whose root is measured at line level; behaviour unchanged | order check + auditor · scope read · related tests in an isolated copy · merge |
| medium | a behaviour change on one path, root measured | small + verifier (full tests, base vs candidate) + breaker if `weight: full` (light: none) |
| large | new rule / parser / heuristic, model prompt or behaviour, many files, anything touching real hardware | medium + breaker at either weight + held-out set (inputs the code chat never saw) + owner trial row |

Measured in the project the kit grew in: another round was needed in 10 % of small, 44 % of medium and 71 % of
large orders (400 orders); by class, 59 % of structural work (parsers, rules) and 10 % of measurements. So a small
job does not need a breaker, and a structural job should expect two rounds.
A small job that still needed a second round counts as medium next time for that class.

## The chain (the verifier sub-agent runs 1-5 and 7; the orchestrator reads its verdict)

1. **Scope.** `git status` first (a dirty folder makes every count worthless). `git log <main>..<hash>`,
   `git show --stat <hash>`. Map every [DO] item of the order to diff lines, or mark it MISSING. Never trust the
   report's "done".
2. **Linters**, if the project has them.
3. **Tests in isolation, base vs candidate.** `isolated_run.py <hash> --base <main>`. Large or slow suites run in
   the background; the merge waits for the number.
4. **Count delta.** The difference in test count is explained file by file; an unexplained delta blocks.
5. **Red is a question, not a verdict.** Does it fail on base too? Does it fail alone? Unrelated failures under
   load point at the environment. A base run counts only if it ran the same test set (read the "ran:" lines): in
   a trial of the kit the base had no tests folder and the runner picked up 26 foreign tests from the machine.
   Why: a change that failed 9, then 5 unrelated tests on a new test machine was innocent; the same tests failed
   the same way on the old code.
6. **Breaker** (where the tier table says). It gets the order's claim, not the code chat's tests; it runs every
   input on new and on base code. Only regressions (new worse than base) and findings from the owner's real use
   block the merge; other edges are written down and left. Why: a job with 82 new green tests and 22/22 own probes
   had two regressions the breaker found.
7. **Fake green.** The new tests really ran: not skipped, not zero collected, and they fail on base where they
   should.
8. **Evidence from the thing itself.** A screenshot comes from the window or widget, a log from the device or
   simulator run, never a region grabbed from the screen. The orchestrator opens it and looks.
9. **Separate pre-check, then merge the verified hash.** `git log <main>..<hash>` as its own command, read it;
   then the project's own merge flow, pinned to that hash (never "push the branch tip").
10. **After merge.** Ledger row, roadmap, trial-debt row if needed, handoff. Tell the owner to restart what they
    run, with what they must and must not see.

## Clean environment has the last word

The owner's machine hides missing dependencies. When a change touches test infrastructure, dependencies or the
build, the candidate also runs in an environment built only from the written dependency list (fresh virtual
environment, container or CI). Why: a suite passed on the laptop and 60 tests failed on a clean machine; an extra
package installed long ago was doing the work silently.

## Hardware and simulators

Models cannot see hardware. A change to code that drives hardware is verified first in the simulator or by
replaying recorded logs, with numbers (success rate over N seeded runs). The hardware trial is a trial-debt row
with a checklist, done with the owner present, and it must produce a log file the agents can read.

## Never

- Say "verified" without a measurement. Say "flaky" after one run (count it on base and candidate).
- Use `git checkout -- <file>` or `git stash` while uncommitted work exists.
- Hand-type a verification input that the code defines (constants, enum values, labels): import it.
