# Claude Code adapter

What is here and how it is wired. Everything else of the kit is tool-neutral and lives in `kit/`.

| File | Role | Installed to |
|---|---|---|
| `skills/noslip-install/SKILL.md` | the install skill; points to `kit/procedures/install.md` | `~/.claude/skills/noslip-install/` or `<project>/.claude/skills/noslip-install/` (by hand) |
| `agents/noslip-auditor.md` | order check and root-claim refutation | `<project>/.claude/agents/` and, without the header, `noslip/agents/auditor.md` |
| `agents/noslip-breaker.md` | breaks a change before merge | same, `noslip/agents/breaker.md` |
| `agents/noslip-verifier.md` | mechanical verification chain | same, `noslip/agents/verifier.md` |
| `start_chat.py` | starts a headless chat without a visible window on Windows | not installed; run from the kit |
| `settings.hooks.json` | SessionStart close check; PreToolUse guard against overwriting an order file | `<project>/.claude/settings.json` if missing, otherwise suggested |

The agents are named `noslip-*` so they never collide with agents of the same role already defined in the user's
own `~/.claude/agents/`.

## Hooks

- SessionStart runs `close_check.py --session-start`; it always exits 0 and its report appears at the start of
  the session.
- PreToolUse on Write runs `order_check.py --write-guard`; exit 2 blocks a Write over an existing file in
  `noslip/orders/`.
- The command uses `$CLAUDE_PROJECT_DIR` and the Python command from the answers (or the one the installer found).
- Status: both fired in headless sessions on Windows, in a trial of the version before this one (same code, other
  names). Not repeated since. The write guard sees only the Write tool, not a file written through the shell.

## Agents right after the install

`.claude/agents/noslip-*` exist only in a session started after the install. In the installing session run one as
`claude -p --agent noslip-auditor --output-format json < <task file>` (same for `noslip-verifier`,
`noslip-breaker`); start a new session when job one is closed, at the latest, so the agents and hooks are loaded in
the chat itself.

## Starting a code chat without the owner pasting it

The orchestrator writes the order to `noslip/orders/<CODE>.md`, checks it, then starts the chat in the background
and waits for it:

    <python> <KIT>/adapters/claude-code/start_chat.py noslip/orders/<CODE>.md <scratch> --model <id> --effort <level> --permission-mode <mode the owner allowed>

- `<id>` is the profile's `model_ids` entry for the model named on line 2 of the order. `--agent <name>` starts one
  of the agents above the same way.
- If `claude` is not on PATH: the environment variable `CLAUDE_CODE_EXECPATH`, then the newest
  `~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude(.exe)`. The starter looks in that
  order.
- The report is the `result` field of `<scratch>/out.json`; refused actions are in `permission_denials`.
- The first run asks the owner whether this command may run; that is their decision. Never change permission
  settings yourself.
- On Windows a session started from a background shell may open a console window for every child process; the
  starter gives it one hidden console. Status: its self-test checks this with a stand-in child; **not tried** with
  a real session.
