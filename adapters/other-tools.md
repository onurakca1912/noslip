# Using NoSlip from other AI tools (Codex, Gemini-style tools, others)

**Status: nothing on this page was tested with the kit.** It is what the design assumes, from the tools' own
documentation as read in November 2026; tools change. Each line marked "untested" must be tried once before it is
trusted. If you try one, an issue with the result is welcome.

## What is the same in every tool

- `AGENTS.md` (or `AGENTS.noslip.md` beside the owner's own file) is the single rule file.
- Everything under `noslip/`: procedures, records, orders, ledger, and the guard scripts. The guards are plain
  Python 3.11.4+ standard library plus git, so every tool gets the same result from them.
- The roles and the loop. Auditor, breaker and verifier are plain prompts in `noslip/agents/*.md`.
- The install procedure: `kit/procedures/install.md` with `install.py --tool codex|gemini|other`.

## How each tool finds the rules

| Tool | Reads | What the kit does | Status |
|---|---|---|---|
| Codex (CLI and app) | `AGENTS.md` from the repo root down to the working folder, merged, up to 32 KiB | nothing extra; the kit's `AGENTS.md` limit (24 KB) stays under it | untested |
| Gemini CLI | `GEMINI.md`; `AGENTS.md` only when its settings name it as a context file | `--tool gemini` writes a one-line `GEMINI.md` pointing to `AGENTS.md` (only if missing) | untested |
| Antigravity | `AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md`; cuts a rule file above 24,000 bytes | same as Gemini; the size guard keeps `AGENTS.md` under 24,000 bytes | untested |
| Cursor | `.cursor/rules/*.mdc` and `AGENTS.md` | nothing extra | untested |
| Claude Code | `CLAUDE.md`; `AGENTS.md` only through `@AGENTS.md` | `--tool claude-code` writes the one-line `CLAUDE.md` | tried on Windows |

If you already have your own `AGENTS.md`, the kit's rules go to `AGENTS.noslip.md` and no tool reads that file until
you add the line the installer suggests.

## What is missing outside Claude Code, and the stand-in

| Missing | Stand-in | Status |
|---|---|---|
| Sub-agent definitions (`.claude/agents`) | start a separate non-interactive session with `noslip/agents/<role>.md` as the prompt plus the task (Codex: `codex exec` with the file as input) | untested |
| The `noslip-install` skill | tell the tool: "Read `<KIT>/kit/procedures/install.md` and follow it." Codex reads skills from `.agents/skills` with the same SKILL.md format; a copy there may work | untested |
| A question tool with options | ask in plain text, one question per message, recommended answer first | - |
| Hooks wired by the installer | these tools have hooks too, but the kit does not configure them; `AGENTS.md` tells the agent to run the guards itself (order check before each order, close check before closing) | untested |
| Unattended code chats | the tool's non-interactive mode with the order file as input; the first run needs the owner's permission decision | untested |

## Rules that matter more outside Claude Code

- Without sub-agents, the writer and the checker must still be different sessions. The owner opens a fresh chat
  for the check if the tool cannot.
- A tool that cannot run shell commands cannot run the guards; then the kit is only text.
