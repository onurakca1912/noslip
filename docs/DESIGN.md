# Design

## Purpose

Give any project, with any AI coding tool, a way of working from day one in which mistakes are seen by someone other
than the one who made them, and a repeated mistake becomes a script. The owner manages and decides; they do not have to
read code.

## Three layers

| Layer | What | In this repository | Installed to |
|---|---|---|---|
| rules | one short file, one line per rule, read by every tool | `kit/AGENTS.template.md` | `AGENTS.md` or `AGENTS.noslip.md` |
| procedures | read only when a step needs them | `kit/procedures/`, `adapters/claude-code/agents/` | `noslip/procedures/`, `noslip/agents/` |
| guards | Python scripts that enforce, standard library and git | `kit/guards/` | `noslip/guards/` |

A rule that is broken twice moves down this table: from a sentence to a script. Rule text should not grow.

## The loop

Proof first → order (checked by a script, then by the auditor) → code chat on its own branch → verification by tier →
merge of the verified commit → ledger, roadmap, trial debt, handoff → a short "why" for the owner → a mistake seen
twice becomes a guard → the session closes when `close_check.py` says CLEAN.

## Decisions

- **Proof before tools.** The definition of done is written in numbers before a framework is chosen.
- **The orchestrator does not touch code.** Otherwise it judges its own work.
- **A cause is measured or marked HYPOTHESIS.** `order_check.py` refuses an order that says neither.
- **Two rounds.** Round 2 fixes regressions only; a third needs the owner's sentence in the order.
- **Ceremony by risk.** Small jobs skip the breaker; the tier is on line 2 of the order.
- **Records are small by construction.** Limits are in `profile.json`, and a script checks them.
- **One visible folder.** Everything lives in `noslip/`, easy to see and to remove. The root rule file and the tool's
  pointer file are the only exceptions, because the tools look for them there.
- **The installer never overwrites.** It writes beside existing files and prints suggestions. This is tested, not
  promised.
- **Guards belong to the core, not to one tool.** Only the hook wiring sits in the Claude Code adapter.
- **English for agents and scripts, the owner's language for the owner.** The language is asked once and kept in
  `profile.json`.
- **The guards parse a few English words:** "Order of work", the status `pending`, `review: <date>`, the bracketed
  sections of an order, `Work order`, `DO NOT PUSH.`. Change a word and you change its parser, template and self-test
  together.

## Where the numbers come from

Percentages and counts in the README, `model_table.md`, `ledger.py`, `verification.md` and those marked (m) in
`mechanisms.md` come from one measurement of the project the kit grew in (989 orders, 20 September to 8 December 2026).
The other "why" lines are single events from that project's notes. Neither source is public, so treat both as the
author's report. The limits of the measurement are in the README.

## Known weak points

- The per-project model table says little until about five jobs per class and model exist. A small project may never
  get there; then the seed table decides, and it comes from another project.
- "Tell it back to me" after every job can tire an owner in a busy week: `teach_back` can be `daily` or `off`.
- A commit subject without `(<CODE>)` counts for every job code it mentions.
- Run and test commands stand in both `profile.json` and `AGENTS.md` and are edited by hand.
