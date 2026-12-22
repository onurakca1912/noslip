---
name: noslip-install
description: Installs NoSlip (a self-checking way of working for AI coding chats - orchestrator, code chats, auditor, breaker, verifier, small records, guard scripts) into the current project, from an idea or into an existing project. Use when the owner says "install noslip", "set up noslip", "start a new project with noslip", or the same in another language.
---

# noslip-install (Claude Code adapter)

1. **Find the kit.** `<KIT>` = `$NOSLIP_HOME`, else `~/noslip`. It must contain `kit/procedures/install.md`.
   If neither does, ask the owner once, in their language: "Which folder did you download NoSlip into?"
2. **Read `<KIT>/kit/procedures/install.md` and follow it step by step.** It is the single source; this file only
   says how Claude Code does the steps.

## Claude Code specifics

- **Questions:** AskUserQuestion, one question per call, recommended option first with "(recommended)". If the
  owner must read something first (the survey map, the list), send it, end the turn, and ask in the next turn: the
  question box can hide the text before it.
- **Host probe:**
  - shell: Bash tool; Python as in `interview.md` "Host probe" (version and `sys.executable` of each candidate;
    3.11.4 or newer, not another project's virtual environment) → `python_cmd`.
  - sub-agents: start the `Explore` or `general-purpose` agent with a one-line read-only task ("list the top
    folder"); a result means yes.
  - headless code chats: `claude -p "reply OK" --output-format json` in the background; a JSON reply means yes.
    If `claude` is not on PATH, find it as `<KIT>/adapters/claude-code/README.md` says before recording "unknown".
  - skills and hooks: this skill ran, so skills = yes. Hooks: Claude Code reads `.claude/settings.json`; whether
    a hook fires is only known after the next session starts (record "configured, not yet seen").
  - browser: are browser tools listed in this session? (yes / no)
- **Install** with `--tool claude-code`. It adds, only when missing: `CLAUDE.md` with `@AGENTS.md`,
  `.claude/agents/noslip-auditor.md`, `noslip-breaker.md`, `noslip-verifier.md`, and `.claude/settings.json` with
  two hooks (session-start close check, order overwrite guard). If `.claude/settings.json` exists, the installer
  prints the hook block as a SUGGEST line: show it to the owner, never merge it on your own.
- **Sub-agents after install:** `noslip-auditor` (ORDER CHECK before every order), `noslip-verifier` (every merge),
  `noslip-breaker` (where the tier table says). They read `noslip/procedures/` themselves. **They and the hooks
  exist only in a session started after the install:** until then run an agent as
  `claude -p --agent noslip-auditor < <task file>`; start a new session when job one is closed, at the latest.
- **Mechanical work** (probe runs, self-tests, requirement extraction) goes to a sub-agent when the step is
  longer than a few calls; read only its result.
