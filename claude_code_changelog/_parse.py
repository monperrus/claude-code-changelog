"""Parse the Mintlify markdown of the changelog page into per-version entries.

The page is served as markdown via ``Accept: text/markdown``, in one of two formats:

- Mintlify source: ``<Update label="VERSION" description="DATE">...</Update>`` blocks
  (served until 2026-10);
- rendered markdown: a ``**VERSION**`` line, a blank line, a date line, then the body up to
  the next version line (served since 2026-10; ``<Expandable>`` groups are bold lines).
"""
from __future__ import annotations

import re
import textwrap
from dataclasses import dataclass

_UPDATE = re.compile(
    r'<Update\s+label="(?P<version>[^"]+)"\s+description="(?P<date>[^"]*)"[^>]*>'
    r"(?P<body>.*?)</Update>",
    re.DOTALL,
)
_TAG = re.compile(r"^\s*</?Expandable[^>]*>\s*$")
_EXPANDABLE = re.compile(r'<Expandable\s+title="([^"]*)"')
_HEADING = re.compile(
    r"^\*\*(?P<version>\d+(?:\.\d+)+[-.\w]*)\*\*[ \t]*\n[ \t]*\n(?P<date>[^\n*]+)\n",
    re.MULTILINE,
)
_VERSION = re.compile(r"^\d+(\.\d+)*([-.\w]*)$")


@dataclass(frozen=True)
class Release:
    version: str
    date: str
    body: str

    def to_markdown(self) -> str:
        return f"# {self.version}\n\n_{self.date}_\n\n{self.body}\n"


def _clean(body: str) -> str:
    """Dedent and turn <Expandable title="N bug fixes"> wrappers into headings."""
    out: list[str] = []
    for line in textwrap.dedent(body).strip("\n").splitlines():
        m = _EXPANDABLE.search(line)
        if m:
            out.append(f"**{m.group(1)}**")
        elif not _TAG.match(line):
            out.append(line)
    text = "\n".join(out)
    return re.sub(r"\n{3,}", "\n\n", textwrap.dedent(text)).strip()


def _parse_rendered(markdown: str) -> list[Release]:
    heads = list(_HEADING.finditer(markdown))
    return [
        Release(m["version"], m["date"].strip(),
                _clean(markdown[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(markdown)]))
        for i, m in enumerate(heads)
    ]


def parse(markdown: str) -> list[Release]:
    """Return releases in page order (newest first). Raises if none are found."""
    releases = [
        Release(m["version"].strip(), m["date"].strip(), _clean(m["body"]))
        for m in _UPDATE.finditer(markdown)
        if _VERSION.match(m["version"].strip())
    ] or _parse_rendered(markdown)
    if not releases:
        raise ValueError("no release found (neither <Update> blocks nor **VERSION** headings): page format changed?")
    return releases
