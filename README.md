# claude-code-changelog

Mirror of the [Claude Code changelog](https://code.claude.com/docs/en/changelog),
one file per version in `versions/`. Updated automatically.

Source: the docs page served as markdown (`Accept: text/markdown`), parsed from its
`**VERSION**` / date headings (rendered markdown, served since 2026-10) or its
`<Update label="VERSION" description="DATE">` blocks (the earlier Mintlify source).

## Usage

    claude-code-changelog --to you@example.org --json

Emails the entries of each unseen version from `monperrus-bot@agents.usemajordomo.com`
via `pigeon send` (run it from the folder whose `agent-permissions.toml` grants that account), then writes
`versions/<version>.md`, commits and pushes; a failed send records nothing, so the next
run retries it. The email starts with the full path of the script that sent it,
then an LLM-ranked list of the most important changes (`best-effort-completions.py
--tier medium`; omitted if every backend fails). Silent when nothing is new; the
first run seeds without email.
Options: `--repo`, `--dir`, `--no-push`, `--dry-run`, `--json`.

## Dev

    python -m venv .venv && .venv/bin/pip install -e '.[dev]' && .venv/bin/pytest
