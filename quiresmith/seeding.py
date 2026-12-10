"""``quiresmith claims seed``: unchecked ledger rows from a manuscript's numbered citations.

For a text written before it had a ledger: every sentence that cites ``[n]`` (also
``[1, 3]`` and ``[2–4]``) becomes one ``unchecked`` row in ``claims/<stem>.jsonl``,
and every entry of its ``References`` section is registered in
``sources/sources.json`` under the key ``<stem>-ref-<n>``. Table rows and list
items are units of their own. Fenced code and code spans are not read.

Seeding only adds: an existing row or source entry is never changed, so it can be
run again after the text has grown. It does not mark anything checked.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from .claims import _settings
from .lint import prose_lines
from .util import QuiresmithError, finding, read_jsonl, rel_posix, report

__all__ = ["seed", "sentences"]

#: Characters of text kept before and after a quoted sentence.
CONTEXT = 40
#: A wider range than this is not read as a citation range (``[1999-2020]``).
MAX_RANGE = 100

_CITE = re.compile(r"(?<!\])\[(\d+(?:\s*[,–-]\s*\d+)*)\](?![(\[:])")
_REFS_HEADING = re.compile(r"^(#{1,6})\s+(?:\d+\.?\s+)?references\b", re.I)
_HEADING = re.compile(r"^(#{1,6})\s")
_REF = re.compile(r"^(?:[-*]\s+)?(?:\[(\d+)\]|(\d+)\.)\s+(.*)$")
_CODE_SPAN = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)")
_MASK = re.compile(rf"{_CODE_SPAN.pattern}|\]\([^)]*\)")
_END = re.compile(r"[.!?][\"”’')*_]*(?:\s*\[[\d\s,–-]+\])?(?=\s+\S|<!--)")
_ABBREV = re.compile(
    r"(?:\b(?:e\.g|i\.e|vs|etc|cf|al|approx|Fig|No|pp?)\.|^\s*(?:[-*]\s+)?\d+\.)$"
)
_URL = re.compile(r"https?://[^\s<>\]]+")


def sentences(line: str):
    """``(start, end)`` of each sentence in one line of Markdown prose.

    A citation written after the full stop stays with its sentence.

    >>> line = "It rose, e.g. by half. [1] It fell [2]. See `a. b` [3]."
    >>> [line[a:b] for a, b in sentences(line)]
    ['It rose, e.g. by half. [1]', 'It fell [2].', 'See `a. b` [3].']
    """
    masked = _MASK.sub(lambda m: "x" * len(m[0]), line)
    start = 0
    for m in _END.finditer(masked):
        if _ABBREV.search(masked[start : m.start() + 1]):
            continue
        yield start, m.end()
        start = len(line) - len(line[m.end() :].lstrip())
    if start < len(line):
        yield start, len(line)


def _cited(unit: str) -> list[str]:
    """The reference numbers cited in ``unit``, in order, each once."""
    out: list[str] = []
    for group in _CITE.findall(_CODE_SPAN.sub(" ", unit)):
        for part in group.split(","):
            ends = [int(n) for n in re.findall(r"\d+", part)]
            if len(ends) == 2 and 0 <= ends[1] - ends[0] <= MAX_RANGE:
                ends = list(range(ends[0], ends[1] + 1))
            out += map(str, ends)
    return list(dict.fromkeys(out))


def _split_references(lines: list[str], prose: set[int]) -> tuple[dict, set[int]]:
    """``({number: entry}, line numbers of the References sections)``."""
    refs: dict[str, str] = {}
    inside: set[int] = set()
    level, last = 0, None
    for n, line in enumerate(lines, start=1):
        if n in prose:
            heading = _HEADING.match(line)
            if heading and level and len(heading[1]) <= level:
                level = 0
            opening = _REFS_HEADING.match(line)
            if opening and not level:
                level = len(opening[1])
                inside.add(n)
                continue
        if not level:
            continue
        inside.add(n)
        entry = _REF.match(line)
        if entry:
            last = entry[1] or entry[2]
            refs[last] = entry[3].strip()
        elif last and line[:1].isspace() and line.strip():
            refs[last] += " " + line.strip()
        else:
            last = None
    return refs, inside


def _source(key: str, number: str, stem: str, entry: str) -> dict:
    url = _URL.search(entry)
    title = entry[: url.start()].strip(" <([") if url else entry
    return {
        "id": key,
        "type": "webpage" if url else "document",
        "title": title or entry,
        **({"URL": url[0].rstrip(".,;)")} if url else {}),
        "note": f"{stem} reference {number}: {entry}",
    }


def _front_matter_lines(lines: list[str]) -> int:
    if lines[:1] != ["---"] or "---" not in lines[1:]:
        return 0
    return lines.index("---", 1) + 1


def seed(
    stem: str,
    *,
    path: str = ".",
    written_by: str = "main",
    settings: dict | None = None,
) -> dict:
    """Add ``unchecked`` rows for the cited sentences of ``chapters/<stem>.md``.

    ``stem`` may also be the path of another Markdown file, relative to the project.
    """
    project = Path(path)
    target = project / stem if stem.endswith(".md") else None
    target = target or project / "chapters" / f"{stem}.md"
    if not target.is_file():
        raise QuiresmithError(f"no such file: {rel_posix(target, project)}")
    verifier = _settings(settings, project).get("verifier", "verifier")
    if written_by == verifier:
        raise QuiresmithError(f"{verifier!r} checks claims, so it cannot write them")
    stem = target.stem
    ledger = project / "claims" / f"{stem}.jsonl"
    sources_path = project / "sources" / "sources.json"
    try:
        sources = (
            json.loads(sources_path.read_text(encoding="utf-8"))
            if sources_path.exists()
            else []
        )
        known = {s.get("id") for s in sources}
    except (ValueError, AttributeError, TypeError) as error:
        raise QuiresmithError(
            f"sources/sources.json is not a list of entries: {error}"
        ) from None

    text = target.read_text(encoding="utf-8")
    lines = text.split("\n")
    skip = _front_matter_lines(lines)
    prose = {n for n, _ in prose_lines(text) if n > skip}
    refs, in_refs = _split_references(lines, prose)

    rows = [r for _, r in read_jsonl(ledger)] if ledger.exists() else []
    rows = [r for r in rows if isinstance(r, dict)]
    have = Counter((r.get("where") or {}).get("quote", {}).get("exact") for r in rows)
    numbers = [re.search(r"(\d+)$", str(r.get("id", ""))) for r in rows]
    last = max((int(m[1]) for m in numbers if m), default=0)

    new: list[dict] = []
    unlisted: dict[str, int] = {}
    offset = 0
    for n, line in enumerate(lines, start=1):
        start, offset = offset, offset + len(line) + 1
        if n not in prose or n in in_refs or line.startswith(("#", "<!--", ":::")):
            continue
        spans = [(0, len(line))] if line.startswith("|") else sentences(line)
        for a, b in spans:
            unit = line[a:b]
            cited = _cited(unit)
            if not cited:
                continue
            for k in cited:
                if k not in refs:
                    unlisted.setdefault(k, n)
            exact = unit.strip()
            if have[exact]:
                have[exact] -= 1
                continue
            at = start + a + len(unit) - len(unit.lstrip())
            new.append(
                {
                    "id": f"c-{last + len(new) + 1:04d}",
                    "text": exact,
                    "where": {
                        "file": rel_posix(target, project),
                        "quote": {
                            "exact": exact,
                            "prefix": text[max(0, at - CONTEXT) : at],
                            "suffix": text[at + len(exact) :][:CONTEXT],
                        },
                    },
                    "sources": [
                        {"key": f"{stem}-ref-{k}", "locator": ""}
                        for k in cited
                        if k in refs
                    ],
                    "status": "unchecked",
                    "written_by": written_by,
                    "checked_by": None,
                    "checked_at": None,
                    "note": "",
                }
            )

    added = [
        _source(f"{stem}-ref-{k}", k, stem, entry)
        for k, entry in refs.items()
        if f"{stem}-ref-{k}" not in known
    ]
    if added:
        sources_path.parent.mkdir(parents=True, exist_ok=True)
        sources_path.write_text(
            json.dumps(sources + added, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    if new:
        ledger.parent.mkdir(parents=True, exist_ok=True)
        old = ledger.read_text(encoding="utf-8") if ledger.exists() else ""
        if old and not old.endswith("\n"):
            old += "\n"
        ledger.write_text(
            old + "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in new),
            encoding="utf-8",
        )
    findings = [
        finding(
            "warning",
            "reference-unlisted",
            f"[{k}] is cited but not in a References section",
            file=rel_posix(target, project),
            line=n,
        )
        for k, n in unlisted.items()
    ]
    return report(
        findings,
        ledger=rel_posix(ledger, project),
        rows_added=len(new),
        sources_added=len(added),
    )
