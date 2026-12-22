# NoSlip

NoSlip is a small way of working for AI coding chats: one chat plans, another writes the code, others try to prove them
wrong, and a mistake recorded twice keeps the closing check red until a script looks for it.

**AI chats say "done" too early.** In the project this grew in, one of the chats had the single task of breaking the
finished work before it was merged. In 100 of its reports read at random, 55 held a real defect that was then repaired
or filed. All the numbers, including the ones that speak against the method, are [below](#what-it-caught-and-what-that-does-not-prove).

It is a folder of procedures, record templates and six Python scripts that you install into your own project. It is
not an app, a service or a model. The scripts need Python 3.11.4 or newer and git, nothing else.

```mermaid
flowchart LR
    A[Work order] --> B[Auditor checks its facts]
    B --> C[Code chat writes it on a branch]
    C --> D[Tests in an isolated copy, new and old code]
    D --> E[Breaker tries inputs the writer did not]
    E -->|regression, one more round| A
    E -->|held| F[Merge, ledger row, handoff]
    F --> G{Same mistake twice?}
    G -->|yes| H[Write a guard script]
    G -->|no| I[Next order]
    H --> I
```

To see one full turn with its real outputs, read the [worked example](examples/tally/README.md).

## What it caught, and what that does not prove

The numbers come from the project this way of working grew in: **989 orders over 80 days** (20 September to 8 December
2026), **one project, one owner**. They describe that practice, not this repository, which was made from it afterwards.

| Part | What the records show | What the same records do not show |
|---|---|---|
| Breaker | 422 orders mention it. Of 100 read at random, 55 had a real defect that was repaired or became an item of its own, 17 only leftovers that were accepted, 27 nothing, 1 was unclear | It misses things: 31 orders it had passed still needed another round, and 13 of 80 changes the owner tried and recorded failed at least once |
| Rounds | Of 332 code orders that needed another round, 172 (52 %) name a breaker finding | Work did not get done in fewer rounds. Finished in one round: 71 % in September, 51 %, 59 %, 62 % in December. Orders per job rose from 1.13 to 1.61 |
| Auditor | 539 corrections in the 112 orders where the count was written down, median 4 per order | When it became the rule for every code order, extra rounds with the order writer's share went from 16.2 % to 13.7 %, which chance can explain. The next 133 first-round orders mention it only 49 times |
| Rules as scripts | "No direct push to main": 1,441 direct commits before the rule was enforced, 0 after it, over 1,078 merges | 8 of 35 project rules named a guard, some of them partial. No class of mistake could be shown to be rarer because of its guard, and one came back after a partial guard |
| Cost | - | 474 merges of records beside 579 merges of code, and 337 KB of rules and procedures. This kit is much smaller, but the checks still cost time and tokens |

Read this with three more things in mind. There was no control group: the same work was never done without the method.
The ledger was filled in by the side being measured, and the same AI model made the measurement. Models changed all
the time, with 18 model names in the ledger. So the honest summary is narrow: it catches mistakes before they reach the
owner, and it holds a rule once a script enforces it. That it makes work faster, cheaper or more solid is not shown.

## Quickstart

You need git and Python 3.11.4 or newer. The commands are the same in PowerShell, bash and zsh; where `python` is not
found, write `python3` (Linux, macOS) or `py -3` (Windows).

### A new project

1. Get the kit. It stays beside your projects, never inside one.

       git clone https://github.com/onurakca1912/noslip
       mkdir my-project
       git -C my-project init

2. Copy the answers file and fill in what you know: name, purpose, the language the assistant should speak with you.

       cp noslip/kit/answers.example.json answers.json

3. Look at the plan, then install. Use `--tool codex`, `gemini` or `other` if you do not use Claude Code.

       python noslip/kit/install.py my-project --answers answers.json --tool claude-code
       python noslip/kit/install.py my-project --answers answers.json --tool claude-code --apply

4. See that it runs, and commit. The first command ends with `self-test: 16/16 passed`, the second with
   `RESULT: CLEAN`. If git answers "Please tell me who you are", run the two `git config` lines it prints and commit
   again. Its warnings about LF and CRLF on Windows are harmless.

       cd my-project
       python noslip/guards/order_check.py --self-test
       python noslip/guards/close_check.py
       git add .
       git commit -m "chore: install noslip"

5. Open your AI tool in `my-project` and say:

   > Read AGENTS.md. You are the orchestrator. Agree the definition of done with me, then write the first work order.

### A project that already exists

1. Clone the kit beside your project (step 1 above, without the `mkdir` and `init`), and commit or put away your open
   changes. Stay on your main branch: the installer remembers its name.
2. Copy the answers file (step 2 above) and fill in `run` and `test` too, for example `"test": "npm test"`.
3. Run the two install commands from step 3 above with your project's folder. If you have an `AGENTS.md`, the kit's
   rules go into `AGENTS.noslip.md` next to it. Your files are not touched; what you would have to add to them is printed
   as `SUGGEST`.
4. Add the suggested lines to your `AGENTS.md` and `CLAUDE.md` yourself. Until you do, your AI tool does not read the
   kit's rules.
5. Check and commit on a branch of its own, then talk to your AI tool as in step 5 above.

       cd your-project
       python noslip/guards/close_check.py
       git switch -c add-noslip
       git add .
       git commit -m "chore: install noslip"

With Claude Code you can let the assistant do all this, including a short interview: copy
`noslip/adapters/claude-code/skills/noslip-install` into `~/.claude/skills/`, open your project and say "install
noslip". With another tool, tell it to read `kit/procedures/install.md` in the clone and follow it.

## What gets installed

    AGENTS.md                  the rules every AI tool reads (AGENTS.noslip.md if you have your own)
    CLAUDE.md                  one line, @AGENTS.md (Claude Code only, if missing)
    noslip/
      ROADMAP.md               definition of done, order of work, open items
      DECISIONS.md             who decided what; pending ones have a date
      TRIAL_DEBT.md            what you still have to try yourself
      HANDOFF.md               where work stopped, at most 4 KB
      HANDBOOK.md              what you learned, half a page per lesson
      REQUIREMENTS.md          only if you named a rule document
      ledger.jsonl             one line per finished job: model, rounds, kind of mistake
      profile.json             settings the guards read: limits, language, test command
      answers.json             your answers from the installation
      orders/  archive/        work orders, never overwritten; old parts of records
      procedures/              eight texts, read when a step needs them
      agents/                  auditor, breaker, verifier
      guards/
        order_check.py         is the order complete: cause measured or marked as a guess, "done" in numbers
        isolated_run.py        runs the tests on a copy of a commit, new and old side by side
        ledger.py              adds a job, shows which model did what, lists repeated mistakes
        size_guard.py          keeps the records short enough to be read
        close_check.py         red while something is forgotten: ledger, handoff, a mistake seen twice
        _profile.py            shared settings
    .claude/agents/noslip-*    the three agents (Claude Code only)
    .claude/settings.json      two hooks: check at session start, no overwriting of orders (Claude Code only, if missing)

To remove it, delete these files and the lines you added yourself.

## What it never does

- It never overwrites or edits a file that exists. A second installation changes nothing.
- Its scripts never use the network, install packages, push, merge or change your code. `isolated_run.py` runs your
  own test command on a copy, and that command does whatever it does. `start_chat.py` in the Claude Code adapter
  starts Claude Code, when you call it.
- It never asks you which model to use. The assistant chooses and writes it down.

## Limits, and what was never tried

- **Linux and macOS:** never tried. A GitHub workflow for both is included but has not completed a run yet. If you try it
  there, an issue that says it worked is as welcome as one that says it did not.
- **Other AI tools:** Codex, Gemini, Cursor and others were never tried with it ([notes](adapters/other-tools.md)). Hooks
  are set up only for Claude Code.
- **Real users:** none so far. The kit itself has run only in small sample projects on Windows, with made-up answers.
  The install skill, the agents and the hooks ran in a trial of the version before this one, under other names.
- **The scripts check form, not truth.** An order can be well formed and wrong, a ledger row well formed and invented.
  A mistake nobody writes into the ledger is not counted, and the close check sees that a guard file exists, not that
  it is any good.
- **Most of it is text an AI is asked to follow.** Nothing but the rule stops it from running tests in the main folder
  or from skipping the auditor. The overwrite hook sees only the Write tool, not a file written through a shell.
- **Checks by the same chat are worth less.** The roles need separate chats. If your tool cannot start them, you have to
  open them yourself.
- **Not built:** a merge script, weekly numbers, a list of known flaky tests. The headings and status words of the
  records stay English in every language, because the scripts read them.
- For a one-hour script this is too much.

## How it differs from rule linters

Tools such as [itsthecsguy/ratchet](https://github.com/itsthecsguy/ratchet) compile rule files into blocks on an AI
tool's calls; NoSlip is the working loop around that (orders, auditor, breaker, isolated tests, ledger), and the two can
be used together. A linter answers "is this call allowed?". NoSlip asks "was the job right, who checked it, and has this
happened before?".

## More

[Design](docs/DESIGN.md) · [Mechanisms and why each exists](kit/procedures/mechanisms.md) ·
[Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

License: [MIT](LICENSE)
