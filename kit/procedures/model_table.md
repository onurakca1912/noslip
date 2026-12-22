# Choosing model and effort per job

The orchestrator chooses; the owner is never asked. The choice is written on line 2 of the order and, when the
job ends, into the ledger (`noslip/ledger.jsonl`). From the ledger the kit derives this project's own table.

## Seed table (until this project has its own rows)

From the ledger of the project the kit grew in: 989 orders, 20 Sep - 8 Dec 2026, two providers. Model names are
left out on purpose (they change every few months); the table names a model *tier*, mapped at install time to the
models this host has (`noslip/profile.json` → `models`: cheap / mid / strong).

| Job class (`--job-class`) | Orders | Needed another round | Start with |
|---|---|---|---|
| measurement (output is a report) | 178 | 10 % | mid; strong only if the question itself is open |
| test_infra | 102 | 21 % | mid |
| mechanical (root known at line level, ≤ 3 files) | 241 | 26 % | cheap, in a new chat |
| ui_feature | 84 | 37 % | strong (visual work needs the best eyes) |
| prompt_behaviour | 48 | 46 % | strong |
| structural (parser, rule, heuristic, new design) | 308 | 59 % | strong + breaker + held-out set; plan for two rounds |
| tooling, network, hardware, docs, research | few or no rows | - | mid; docs cheap |

By tier (22 Oct - 8 Dec): small 10 % (113 orders), medium 44 % (183), large 71 % (104).

What the seed cannot tell: 953 of 989 orders ran at medium effort, so the ledger cannot show whether higher effort
helps. It is not a fair comparison of models either: easy jobs went to small models. Default effort is medium;
when a job is unclear, raise the model, not the effort.

## Rules that held

- A second round goes to a new chat with the order written in full; "that chat knows the topic" is not a reason.
- A job that failed because the chat skipped a test or a file: same model, one effort step up.
- The strongest model is not a quota to spend; it is for what the cheaper ones measurably failed twice.
- A new model enters the table with its first rows marked "first round"; outside benchmarks are only a prior,
  the ledger wins.

## This project's own table

`{{PYTHON}} noslip/guards/ledger.py table` prints, per job class, every model used with its job count and
second-round rate, and a suggestion. A cell replaces the seed only after `ledger_min_rows` jobs (default 5):
with fewer rows the numbers are noise, and a small project may never have enough of them. It also lists mistake
classes seen twice without a guard.

## Ledger fields (closed lists; `ledger.py add` refuses anything else)

| Field | Values |
|---|---|
| date | YYYY-MM-DD |
| item | roadmap code, e.g. the pattern in `profile.json` → `item_pattern` |
| provider | anthropic · openai · google · other |
| model | versioned name as the tool shows it (must contain a digit) |
| effort | low · medium · high · max |
| job_class | measurement · mechanical · structural · test_infra · ui_feature · prompt_behaviour · tooling · network · hardware · docs · research |
| tier | small · medium · large |
| result | clean · R2 · R3 |
| r2_owner | code-chat · orchestrator · mixed · - |
| error_class | short slug naming the mistake behind a second round, or - |
| note | one line: merge hash, what was found |

Why closed lists: 50 hand-typed rows were once unreadable for the statistics until repaired.
