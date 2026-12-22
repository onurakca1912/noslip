# Mechanisms: why each one exists, and when it is on

Every mechanism is in the kit because leaving it out cost something in the project the kit grew in. A mechanism a
project does not need stays off. Numbers marked (m) come from the measurement described in the kit's README; the
others are single events from that project's own notes and cannot be checked from here. Default column: **on** =
installed and active · **light/full** = active only at that weight · **off** = optional, turn on when the cost in
the reason column appears in this project.

| # | Mechanism | What it cost when missing | Default |
|---|---|---|---|
| 1 | One `AGENTS.md` all tools read, tool files only point to it | the handoff lived in one tool's memory; another tool could not continue the work | on |
| 2 | Orchestrator never touches code | the writer judging its own work: "57 tests pass" was true only in the condition it chose | on |
| 3 | Work order file + `order_check.py` | in 22 reviewed sessions, model names without a version in about 26 of 86 orders, a drifted section label 40 times | on |
| 4 | Auditor checks every order's facts before sending | 539 corrections in the 112 orders where the count was written down, median 4 per order (m); the order's writer had a share in 168 of 332 extra rounds (m) | on |
| 5 | Root cause measured or labelled HYPOTHESIS | three rounds spent on a bug whose root was one command away (the process had started before the fix) | on |
| 6 | At most two rounds; round 2 fixes regressions only | a fourth round the owner had to stop; a "cheap" extra fix in a last round deleted legitimate output | on |
| 7 | Ceremony by tier (small/medium/large) | every job got the full process, slow and token-hungry; another round was needed in 10 % of small and 71 % of large orders (m) | on |
| 8 | Tests only in an isolated copy | a test in the main folder deleted production data once | on |
| 9 | Base vs candidate on red (`isolated_run.py --base`) | 9, then 5 unrelated failures on a new test machine; same on old code, so the change was innocent | on |
| 10 | Breaker before merge | 82 new green tests and 22/22 own probes; the breaker still found 2 regressions | full: medium+large · light: large |
| 11 | Verifier as a cheaper sub-agent | almost all of the strongest model's volume was the orchestrator re-reading its own history | on |
| 12 | Clean environment has the last word | a suite green on the laptop had 60 failures on a clean machine (hidden dependency) | on when test infra or dependencies change |
| 13 | Decision ledger with review dates | decisions with a pending follow-up were forgotten; parked work vanished until the owner raised it again | on |
| 14 | Trial-debt list, at most 3 open | 99 jobs merged in a week, 7 features never tried by the owner, one panel dead for a day | on |
| 15 | Handoff note in the repo, at most 4 KB | the handoff grew to 261 KB; every new chat started expensive | on |
| 16 | Size guards on records | a roadmap grew to 452 KB (about 200k tokens), a second one to 270 KB | on |
| 17 | Dispatch ledger → model and effort table | model choice by habit; structural orders need another round in 59 %, measurements in 10 % (m), invisible without the ledger | on |
| 18 | A mistake seen twice becomes a guard | rules existed and broke again: orders were overwritten 3 times until a hook stopped it | on |
| 19 | Order overwrite guard (tool hook) | 3 overwritten orders; the files were git-ignored, no undo | on where the tool has hooks |
| 20 | Preconditions tried before an unattended start | three empty unattended rounds in one night | on |
| 21 | Search for an existing open-source tool before ordering a new component | a parser was ordered without looking | on |
| 22 | Teaching: "why" + "tell it back", handbook | the owner could not explain what had been built | on |
| 23 | Short messages, one question at a time | long proposals were skipped and decisions were missed | on |
| 24 | CI gate on every merge | no measured gap where the merge step already runs the full tests before and after | off |
| 25 | Hidden test set the code chat never sees | a tuned feature passed its own sets and failed a question type nobody had listed | large tier only |
| 26 | Known-flaky list with expiry dates | a flaky test was blamed on new code until counted 30 runs on each side | off |
| 27 | Weekly self-check numbers (second-round rate, trial debt, record sizes) | the second-round rate doubled unnoticed in one week | off (not built) |

## The ladder (how a lesson becomes a mechanism)

mistake → one line in the ledger (`--error-class <slug>`) → the same class a second time → `close_check.py`
turns red until a guard script exists and is listed in `noslip/profile.json` under `guards` → the guard is tested
once with a deliberately broken sample → from then on that guard decides, not a memory. Rule text does not grow;
the number of guards does.

What the ladder does not do: it cannot see a mistake nobody wrote into the ledger, and `close_check.py` checks that
the listed guard file exists, not that it is good.
