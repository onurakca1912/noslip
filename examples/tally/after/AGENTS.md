# AGENTS.md — tally

<!-- Installed by NoSlip on 2026-12-22. Every AI tool reads this file first. One line per rule; keep it under
150 lines and 24 KB (size_guard.py checks). Procedures live in noslip/procedures/ and are read only when the step
needs them. New project rules go to the last section, one line each. -->

Read order for a new session: this file → `noslip/HANDOFF.md` (where we stopped) → `noslip/ROADMAP.md` (order of
work). Never read a long record whole; search for its newest entry.

## Project
- What: A small command-line tool that adds up a time sheet
- Done means: the "Definition of done" block in `noslip/ROADMAP.md`. What that block cannot measure is not done.
- Run: `python tally.py sheet.txt` · Test: `python -m unittest`
- Weight: full (light: breaker only on large jobs · full: breaker on medium and large).
- Python for the guards: `python`.

## The owner
- The owner manages and decides; do not expect them to write code. Talk to them in English: 2-4 short lines,
  one question per message, recommended option first, words they can answer.
- Never ask them about models, effort or usage limits. Choose (`noslip/procedures/model_table.md`) and record.
- Go to them only for: their decisions (look, feel, priority, new feature) · anything irreversible or outward
  (delete, publish, send, spend, power or move real hardware) · the same item failing after two rounds ·
  their eyes or hands · a limit reached. Otherwise keep working; waiting for them is not idle.
- After each finished job: "Why we did it this way" in two lines and one "Tell it back to me" question.
- Their never list: a wrong total without an error

## Roles (noslip/procedures/roles.md)
- Orchestrator: order of work, work orders, starting code chats, verification, merge, records. Never edits
  source code or tests with any tool. Mechanical work goes to cheaper sub-agents; it reads their verdicts.
- Code chat: one order, its own branch and commit, never pushes, states assumptions before coding, never weakens
  or skips a test, ends its report with "Could not verify".
- Auditor (`noslip/agents/auditor.md`), breaker (`noslip/agents/breaker.md`), verifier (`noslip/agents/verifier.md`).
- The writer never verifies its own work.

## The loop
1. Proof before tools: the Definition of done comes from `noslip/procedures/proof_recipes.md`, in numbers.
2. One job = one order file in `noslip/orders/` (`noslip/procedures/work_order.md`). Root cause measured or
   labelled HYPOTHESIS. `python noslip/guards/order_check.py <file>` says CLEAN, then the auditor checks it.
3. The tier on line 2 of the order sets the verification chain (`noslip/procedures/verification.md`).
4. At most two rounds per job; round 2 fixes regressions only; a third needs `OWNER-OK:` in the order.
5. After merge: `python noslip/guards/ledger.py add …`, roadmap line, trial-debt row if the owner must try
   it, handoff.
6. A mistake class seen twice becomes a guard script, not a longer rule (`noslip/procedures/mechanisms.md`).
7. A session closes only when `python noslip/guards/close_check.py` says CLEAN.

## Never
- Run a test in the main working folder: `python noslip/guards/isolated_run.py <hash> --base <main>`.
- Discard uncommitted work: no `git checkout -- <file>`, no `git stash`.
- Push to the main branch directly or push anything but the verified hash. If the project has its own flow (pull requests, CI), it wins. Otherwise code chats commit on a branch `job/<CODE>` and the orchestrator merges the verified hash after a separate `git log <main>..<hash>` read.
- Commit secrets (`.env`, keys, tokens). Put needed settings into an example file instead.
- Overwrite or delete the owner's existing rules or notes; add beside them.
- Call a report "done": a report is a claim, a measurement by someone else is the result.
- Send power or motion commands to real hardware without the owner present.

## Language
- Rules, orders, reports, code comments, commit messages: English. Text for the owner: English. Their own
  sentences and test sentences stay verbatim in whatever language they were said.
- Headings, column names and status words in the records stay English: the guards read them.
- Commit trailer: `Co-Authored-By: <the committing model, full name and version>`.

## Records (size limits in `noslip/profile.json`; `size_guard.py` checks them)
- `noslip/ROADMAP.md`: Definition of done, order of work (at most 10 rows), open items, recently closed.
- `noslip/DECISIONS.md`: one row each, pending rows carry a review date.
- `noslip/TRIAL_DEBT.md`: paths the owner still has to try (at most 3 open before new features stop).
- `noslip/HANDOFF.md`: at most 4 KB, rewritten not appended.
- `noslip/HANDBOOK.md`: what the owner learned, half a page per lesson.
- `noslip/ledger.jsonl`: one row per finished job (`ledger.py`).

## Project rules (one line each, newest last; a rule broken twice becomes a guard instead of a longer line)
