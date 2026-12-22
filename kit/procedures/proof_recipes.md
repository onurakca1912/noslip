# How do we prove it works? (step one in every project)

Before any tool, framework or library is chosen, write down how the project will be proven to work, in numbers.
The output is the "Definition of done" block in `noslip/ROADMAP.md`: at most five lines, in the owner's language,
each with a number and its scope, agreed by the owner. Tools are then chosen because they make those numbers
measurable. The one exception is the proof harness itself (a simulator, for example): it is the first tool.

Why first: in one project tests proved the pipe worked (inputs arrive, nothing leaks) while the answers coming
out of it were wrong; the only correctness check held none of the owner's real question types. A long, confident
answer looks right to everyone.

## Rules for every recipe

- **Scope with every number:** "<N> of <M> in set <S>, two runs", never "works in general".
- **Two runs** for anything probabilistic (models, simulators with noise, timing); write both numbers.
- **What was not measured is written as "not measured"**, never left blank.
- **The owner's real sentences, inputs and failures become test cases**, verbatim, the day they happen.
- **Neighbours:** for every change ask "what could this break that I am not measuring?" and add that slice.
- **The proof harness is the first tool.** If nothing can measure a number yet, building that is job one.
- If the numbers depend on a document that does not exist yet (a rule book, a grading rubric), write the line
  with "when the document arrives" in place of the number and make "get the document" the first roadmap item.

## Recipes

Pick the closest type; a project can combine two (a robot with a web dashboard = robotics + service).

### 1. Software service (API, backend, bot)
- Models can see: code, tests, HTTP responses, logs. They cannot see: real traffic, production data.
- Harness: a smoke script that starts the service in a clean environment and calls every public endpoint; an
  error log the agents can read.
- Numbers: smoke checks passing <N>/<N> · error rate under <load> · response time at the 95th percentile ·
  recovery after a restart.
- Done line form: "all <N> endpoints work on a clean install; under <load> the error rate stays below <X> %".

### 2. Desktop app
- Models cannot see the window. Make it visible: screenshots produced by the window or widget itself, a
  freeze/crash log with timestamps, the owner's real inputs as tests.
- Numbers: start-and-close smoke passes · freezes per day from the log · the owner's real inputs answered
  correctly <N>/<M>.
- Done line form: "at most <X> freezes logged in <days> days; <N>/<M> of the owner's real inputs correct".

### 3. Game
- Models cannot play by looking. Make it visible: an agent-runnable scene loader or scripted playthrough,
  in-game captures written to files, balance numbers from simulated matches.
- Numbers: scripted playthrough reaches <checkpoint> · simulated win rates per option inside <range> ·
  frame time under <ms> on the target machine.

### 4. Robotics / embedded, with a simulator
**Simulation and logs first: models cannot see or touch hardware.** Everything an agent verifies must be a file
it can read: simulation results, logs, recorded sensor data. Order of work:
1. Rule book → the list of scored and mandatory tasks (`noslip/REQUIREMENTS.md`, with page numbers).
2. A simulator that can run those tasks headless, so agents can run it unattended and get logs.
3. One log format for simulator and robot alike, so the same checks read both.
4. Bench tests on recorded data (replay) before any field test.
5. Hardware trials with the owner present, each producing a log; each is a trial-debt row with a checklist.
6. Compare simulator numbers with the first hardware numbers; the gap is a number too.

**Choosing a simulator from the rules** (do not choose by popularity, and do not take a name from this kit; read
the rules):
1. Read the rule book for: scored tasks and how they are scored; the environment (ground or water, terrain,
   waves or current, light, positioning availability); software or formats the organiser mandates or provides;
   allowed sensors and compute; communication limits and required autonomy level; how results are reported.
2. If the organiser provides or names a simulation environment, use it.
3. Otherwise keep only candidates that support the framework or message formats the team must use.
4. Of those, keep the ones that model the environment features the scored tasks depend on, at the fidelity the
   tasks need.
5. Of those, prefer what runs headless on the machines the team has and writes logs, then what the team knows.
6. Record the choice in `noslip/DECISIONS.md` with the rule-book pages it rests on.

- Numbers: task success over <N> seeded simulator runs (seeds recorded) · time per task · failures by category ·
  simulator-to-hardware gap on the first <K> hardware trials.
- Safety: no agent sends power or motion commands to real hardware unattended; the owner is present.
- Teaching: the owner may not know the hardware. Before each hardware decision of theirs, give the four-line
  explainer (`roles.md` "Teaching").

### 5. Data / ML
- Fix the held-out set before any tuning; the code chat never sees it. Measure a baseline first.
- Numbers per slice, not one total: "slice <A>: <N>/<M>, slice <B>: …"; unmeasured slices are named.
- Two runs per number; a change is better only if both runs say so.
- Every rule or prompt change gets a neighbour slice it must not break, plus an ordinary-use slice.

### 6. Team or school project
- The grading rubric or assignment text is the rule book: every rubric item becomes a check with an owner.
- Several people's ideas become one plan: list them, map each to rubric items, choose by points × feasibility ×
  time left. Record who decided what in the decision ledger.
- Every teammate's part has an interface the others call; a small contract test guards it.
- The deadline is a timebox: the last week is demo rehearsal, not new features.
- Numbers: rubric items with a passing check <N>/<M> · demo script runs end to end on a clean machine ·
  rehearsal time within the limit.

## Writing the Definition of done with the owner

Draft it yourself from the recipe, then ask one question: "Can we call it done when these are true?" with the
draft in the question. Change what they change. Write the date of their OK in the heading of the block.
