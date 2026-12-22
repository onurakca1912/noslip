# Changelog

## v0.1.0 (not released yet)

First public version.

- Core: `AGENTS.md` template, eight procedures, six record templates.
- Six guard scripts, each with `--self-test`: `order_check`, `size_guard`, `ledger`, `isolated_run`, `close_check`
  and the shared `_profile`.
- `install.py`: prints a plan first, never overwrites, keeps the owner's language as a setting.
- Claude Code adapter: install skill, three agents, two hooks, headless starter. Notes for other tools, untested.
- `tools/check_private.py`: fails on user folders, e-mail addresses, private addresses and a private word list.
- A worked example in `examples/tally`.
