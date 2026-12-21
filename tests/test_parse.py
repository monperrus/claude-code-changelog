from __future__ import annotations

import pytest

from claude_code_changelog._parse import parse

SAMPLE = """# Claude Code changelog

<Update label="2.1.2" description="October 15, 2026">
  **Added**

  * Added X

  <Expandable title="2 bug fixes">
    * Fixed Y
  </Expandable>
</Update>

<Update label="2.1.1" description="October 14, 2026">
  * Fixed Z
</Update>
"""


def test_parse_order_and_fields():
    rs = parse(SAMPLE)
    assert [r.version for r in rs] == ["2.1.2", "2.1.1"]
    assert rs[0].date == "October 15, 2026"
    assert "**2 bug fixes**" in rs[0].body and "<Expandable" not in rs[0].body
    assert rs[1].body == "* Fixed Z"


def test_no_blocks_raises():
    with pytest.raises(ValueError):
        parse("<html>changed</html>")


def test_bad_label_skipped():
    rs = parse(SAMPLE + '<Update label="../x" description="d">a</Update>')
    assert len(rs) == 2


def test_mail_body_header_and_priorities():
    from claude_code_changelog._cli import mail_body

    rs = parse(SAMPLE)
    body = mail_body(rs, "/x/bin/claude-code-changelog", "* Added X")
    assert body.startswith("Sent by `/x/bin/claude-code-changelog`")
    assert body.index("Most important") < body.index("2.1.2")
    assert "Most important" not in mail_body(rs, "s", None)


RENDERED = """# Claude Code changelog

Run `claude --version` to check your installed version.

**2.1.353**

December 18, 2026

**Added**

* Added X

**90 bug fixes**

* Fixed Y

**2.1.352**

December 17, 2026

* Bug fixes and reliability improvements
"""


def test_parse_rendered_markdown():
    rs = parse(RENDERED)
    assert [(r.version, r.date) for r in rs] == [
        ("2.1.353", "December 18, 2026"), ("2.1.352", "December 17, 2026")]
    assert rs[0].body == "**Added**\n\n* Added X\n\n**90 bug fixes**\n\n* Fixed Y"
    assert rs[1].body == "* Bug fixes and reliability improvements"


def test_bold_section_titles_are_not_versions():
    rs = parse(RENDERED)
    assert all(r.version[0].isdigit() and "." in r.version for r in rs)
