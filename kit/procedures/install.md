# Installing NoSlip into a project (any AI tool)

The single source of the install procedure. Tool adapters (`adapters/`) only add how their tool does a step.
`<KIT>` is the folder of this kit's clone (environment variable `NOSLIP_HOME`, else `~/noslip`). It stays beside
the project, never inside it: the kit installs into a folder that is also called `noslip/`.
Nothing is written into the project before step 6, and nothing that exists is ever overwritten.

## 0. Mode
Empty folder, or only a README or rule document → **from an idea**. Anything else → **existing project**
(`interview.md` "Which mode?").

## 1. Probe the host (try; do not ask)
Follow `interview.md` "Host probe". Write the results into the answers (`host`), and the Python command that
worked into `python_cmd`. A capability you could not try is "unknown", never "yes".

## 2. Survey (existing project only; read-only)
`interview.md` Mode B step 1. Keep the "Current state" draft outside the project until step 6.

## 3. Interview
`interview.md`: the language first, then the Mode A or B questions, one per message, the owner's words verbatim
into `owner_words`.
Choose the weight yourself; do not ask: **light** by default; **full** when it is a team project, touches real
hardware, has a dated deadline with stakes, or already had bugs that only a breaker found.

## 4. Proof first
Pick the recipe in `proof_recipes.md`, draft the Definition of done (at most five lines, each with a number and
its scope), ask "Can we call it done when these are true?" with the draft inside the question. The owner's version
goes into `done_definition`.

## 5. One list, one OK
Show one short list in the owner's language: what will be installed, what will not and why (`mechanisms.md`
defaults for the chosen weight), which existing files stay untouched. One question: "Shall I install it?". Wait
for the OK.

## 6. Install
Write the answers to a file outside the project, then:

    <python> <KIT>/kit/install.py <project> --answers <answers.json> --tool <claude-code|codex|gemini|other>
    <python> <KIT>/kit/install.py <project> --answers <answers.json> --tool <...> --apply

Read every "skipped" and "SUGGEST" line. Suggestions are proposals to the owner for their own files; apply one
only after they say yes. A "WARNING placeholder" line means an answer is missing: fill it, then fix the file.

## 7. Measure that each guard works (a guard not tested on a broken sample is not installed)
From the project root:
- `<python> noslip/guards/<name>.py --self-test` for each of `_profile`, `order_check`, `size_guard`, `ledger`,
  `isolated_run`, `close_check`: every one ends with "self-test: n/n passed".
- Write a deliberately broken order to a temporary file outside the project (no "DO NOT PUSH." line, a model
  name without a version) and run `order_check.py` on it: it must print ERROR lines.
- `size_guard.py` on the project: CLEAN. `close_check.py --session-start`: runs and prints its report.
- Existing project: the run and test commands still give the same result as in the survey.

## 8. First records
- `noslip/ROADMAP.md`: the Definition of done, the "Current state" map (existing project), and "Order of work" with
  the first three jobs. From an idea, job one is usually "build the proof harness" or "get the rule document".
- `noslip/REQUIREMENTS.md` (only with a rule document): a sub-agent extracts the requirements with page numbers;
  you spot-check five rows against the document.
- `noslip/DECISIONS.md`: weight, mode, and every decision the owner made in the interview (their words).
- `noslip/HANDOFF.md`: what runs, what is next.

## 9. Commit
New empty project: one commit `chore: install noslip` on the main branch. Existing project: the same commit on
its own branch, merged through the project's own flow after step 7 is green. No push without the owner's OK on
first install.

## 10. Tell the owner (their language, at most four lines)
What is ready, the first job you are starting now, and one "Tell it back to me" question about the Definition of
done (for example, why each line has a number). Then start job one; do not wait idle. Agents and hooks installed
into the project may exist only in a session started after the install: the tool's adapter names the command that
works at once and when to start a new session.

## Later steps in an existing project
Install one more part at a time; after each part: "does it still run, is the test count the same?" measured, not
asked.
