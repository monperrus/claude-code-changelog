from __future__ import annotations

import subprocess

import pytest

from claude_code_changelog import _cli
from claude_code_changelog._parse import Release, parse

SAMPLE = """# Claude Code changelog

<Update label="2.1.2" description="October 15, 2026">
  * Added X
</Update>
"""


@pytest.fixture
def pigeon(monkeypatch):
    calls: list[tuple[list[str], str]] = []
    code = [0]

    def run(argv, **kw):
        calls.append((argv, kw["input"]))
        return subprocess.CompletedProcess(argv, code[0], "", "no grant")

    monkeypatch.setattr(_cli.subprocess, "run", run)
    monkeypatch.setattr(_cli, "prioritize", lambda _c: None)
    return calls, code


def test_mail_is_markdown_sent_with_pigeon(pigeon):
    new: list[Release] = parse(SAMPLE)
    _cli.send_mail("a@example.org", new)
    ((argv, body),) = pigeon[0]
    assert argv[:2] == ["/usr/local/bin/pigeon", "send"] and "--markdown" in argv
    assert argv[argv.index("--to") + 1] == "email:a@example.org"
    assert argv[argv.index("--as") + 1] == f"email:{_cli.SENDER}"
    assert "Added X" in body


def test_failed_send_records_nothing(pigeon, monkeypatch, tmp_path):
    pigeon[1][0] = 4
    monkeypatch.setattr(_cli, "fetch", lambda _url: SAMPLE)
    versions = tmp_path / "versions"
    versions.mkdir()
    (versions / "2.1.1.md").write_text("old")
    with pytest.raises(RuntimeError, match="no grant"):
        _cli.main(["--repo", str(tmp_path), "--to", "a@example.org", "--no-push"])
    assert [f.name for f in versions.iterdir()] == ["2.1.1.md"]
