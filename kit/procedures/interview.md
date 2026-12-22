# Survey and interview (both start modes)

## Rules for asking (they matter more than the questions)

- Measure before you ask. Ask the owner only what cannot be read from the folder or tried on the host.
- One question per message, in the owner's language, in words they can answer, with one short example. Recommended
  answer first, marked "(recommended)". If they say "you decide", decide, record it, move on.
- The questions below are written in English; translate them, do not paste them.
- After the language: from an idea at most 7 questions, into an existing project at most 5. Stop earlier when you
  have enough.
- Never ask about models, effort, usage limits or technical choices; those are yours.
- The answers go verbatim into `noslip/answers.json` (field `owner_words`) and into the decision ledger.

## First question in both modes: the language

"Which language shall I speak with you?" Recommend the language of the owner's first message. The answer goes into
`language`; the installer writes it into `noslip/profile.json` and the rule file. It covers everything the owner
reads. Rules, orders, reports and code comments stay English, and so do the headings, column names and status
words of the records, because the guards read them.

## Which mode?

- **From an idea:** the folder is empty, or holds only a README or a rule document.
- **Into an existing project:** there is code, notes or history. Then nothing is written before the survey is
  done and the owner has approved one list.

## Mode A: from an idea

Questions, in this order; skip what the folder already answers:
1. "What do you want to see when this project is finished? One sentence is enough." (example: "the robot finishes
   the course without losing the line")
2. "Who will judge it or use it?" (you / a teacher / a jury / someone else)
3. "What is the deadline? Are there deliveries before it?"
4. "Is there a specification, a rule book or an assignment text? If so, put the file into this folder."
5. "Is there a team? What is your part, and who does what?"
6. "Which AI tools do you have access to, and what is your monthly spending limit?" (example: "one subscription,
   nothing else, no extra payments")
7. "Is there anything that must never happen?" (examples: "do not run the real motor when I am away", "do not
   send data out")

Then:
- **Requirements.** If a rule document exists, a sub-agent extracts every scored or mandatory requirement into
  `noslip/REQUIREMENTS.md` (one row each, with page). If it does not exist yet, "get the document" is roadmap
  item one and the numbers in the Definition of done wait for it.
- **Proof.** Pick the recipe in `proof_recipes.md`, draft the Definition of done, get the OK (one question).
- **Research.** What the team must learn or collect (datasheets, rule clarifications, earlier reports) becomes
  measurement orders whose output is a short report, not code.

### Team variant (several people's ideas)
- "Who in the team has which idea? Write each in one sentence, or paste the messages here."
- Then map ideas to rubric or rule items, propose one plan with an order and owners, and ask only: "Shall we go in
  this order?" Disagreements between teammates are the owner's decision, never yours.

## Mode B: into an existing project

### 1. Read-only survey (no questions, no writes)
- Stack and how it runs (README, build files, scripts); try the run and test commands in an isolated copy and
  write the counts.
- History: last 30 commits, open branches, where work stopped.
- Existing rules and notes for any AI tool: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/`, `.github/`,
  roadmap or todo files, with sizes. **Never overwrite or delete them; the kit adds beside them.**
- Known bugs: issue lists, TODO/FIXME counts, failing tests.
- Records that grew too large (over the size limits in `noslip/profile.json` defaults).

### 2. "Current state" map (goes into `noslip/ROADMAP.md`)
Three lists, each line with its evidence (command + result): works · half done · broken. Plus "not measured".

### 3. Questions (at most 5)
1. "What are you working on right now? I will install without disturbing it."
2. "Which of these notes are up to date?" (list the notes found, with dates)
3. "What tires or annoys you most?"
4. "What do you want to see when this project is finished?" (only if the notes do not say)
5. Question 6 of Mode A (tools and spending), if not known.

### 4. One list, then small steps
Show one list: "I will install these / I will not install these, because …", one line each. After the OK install
one part at a time and check after each: does it still run, is the test count the same?

## Host probe (both modes; try, do not ask)

| What | How to learn it |
|---|---|
| shell | `git --version`; for each of `python`, `python3`, `py -3` print version and `sys.executable`; keep the first that is 3.11.4 or newer and does not live inside another project's virtual environment. Without `python_cmd` in the answers the installer makes the same choice itself |
| sub-agents | start one with a one-line read-only task; it either answers or the tool does not exist |
| headless code chats | run the tool's non-interactive command with a one-line prompt |
| skills / hooks | does the tool read its skills folder and its settings hooks? (see `adapters/`) |
| browser | is a browser tool listed? try opening a local file |

Ask only what cannot be measured: subscriptions, which models may be used, spending limit.

## The answers file (read by `install.py`, kept as `noslip/answers.json`)

Fields: `project`, `purpose`, `language`, `run`, `test`, `weight` (light/full), `never` (list), `done_definition`
(list of lines), `models` (`{"cheap": "...", "mid": "...", "strong": "..."}`, versioned names), `model_ids` (same
keys, the id the tool's command takes), `python_cmd`, `tool`, `date`, `mode` (idea/existing), `rule_document` (path
or empty), `host` (probe results), `owner_words` (list, verbatim). Missing fields get a visible "(not known yet)"
in the installed files. `answers.json` is committed with the project: before a project goes public, read what
`owner_words` says.
