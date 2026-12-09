"""``quiresmith lint``: the project's checks in one report.

Four parts, each a list of findings:

- **chapters** (here): the ``chapters:`` reading order of ``.quiresmith.yaml`` names
  only files that exist, and lists every chapter (an unlisted one is a warning: it is
  built after the listed ones);
- **notes** (here): every note has an ``id`` in its front matter, ids are unique,
  relative Markdown links resolve, every note is linked from a chapter or another
  note (orphans are warnings), and every citation (``[@key]``, ``[see @key; @other]``)
  is in ``sources/sources.json``. Fenced code and code spans are not read, and a
  citation key starts at a word boundary, so ``NDCG@10`` or ``arr[0](1)`` in code are
  neither citations nor links;
- **claims**: :func:`quiresmith.claims.check`;
- **editions, cut markers and figures**: ``bindmark.lint`` through the ``render=``
  seam (:func:`quiresmith.kit.lint_kit`), with the project's figure thresholds and
  theme. The kit's per-chapter statistics are in the report under ``chapters``.
"""

from __future__ import annotations

import json
import re
from typing import Any
from pathlib import Path

from . import claims as _claims
from .kit import DEFAULT_RENDER, chapter_order, lint_kit
from .settings import CONFIG_FILE, load_settings, project_config, theme_path
from .util import (
    QuiresmithError,
    rel_posix,
    finding,
    report,
    split_front_matter,
)

__all__ = ["lint", "lint_notes", "chapter_files", "chapter_plan", "prose_lines"]

_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_CODE_SPAN = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)")
_CITE_KEY = re.compile(r"(?<![\w@.])@([A-Za-z0-9_][\w:.\-]*)")


def chapter_plan(
    project: str | Path, config: dict | None = None
) -> tuple[list[Path], list[dict]]:
    """The chapter files in reading order, and findings about the ``chapters:`` list.

    With a ``chapters:`` list in ``.quiresmith.yaml`` (file names in ``chapters/``), the
    listed files come first, in that order, and any other chapter follows in the book
    kit's order with a warning. Without one, the kit's order applies: front-matter
    ``order``, then natural name order (``ch2`` before ``ch10``). A listed name with no
    file is an error finding and is left out.
    """
    project = Path(project)
    folder = project / "chapters"
    found = chapter_order(folder)
    listed = (project_config(project) if config is None else config).get("chapters")
    if not listed:
        return found, []
    if not isinstance(listed, list) or not all(isinstance(n, str) for n in listed):
        raise QuiresmithError(
            f"`chapters:` in {CONFIG_FILE} must be a list of file names in chapters/"
        )
    out: list[Path] = []
    problems: list[dict] = []
    for name in dict.fromkeys(listed):
        path = folder / name
        if path.is_file():
            out.append(path)
        else:
            problems.append(
                finding(
                    "error",
                    "chapters-list-missing",
                    f"`chapters:` in {CONFIG_FILE} names {name}, which is not in chapters/",
                    file=CONFIG_FILE,
                )
            )
    named = {p.resolve() for p in out}
    for path in found:
        if path.resolve() not in named:
            out.append(path)
            problems.append(
                finding(
                    "warning",
                    "chapter-unlisted",
                    f"not in the `chapters:` list of {CONFIG_FILE}; built after the listed chapters",
                    file=rel_posix(path, project),
                )
            )
    return out, problems


def chapter_files(project: str | Path, config: dict | None = None) -> list[Path]:
    """The chapter sources in reading order (:func:`chapter_plan`).

    Raises :class:`~quiresmith.util.QuiresmithError` when the ``chapters:`` list names a
    missing file, so a build never silently drops a chapter.
    """
    files, problems = chapter_plan(project, config)
    errors = [p["message"] for p in problems if p["level"] == "error"]
    if errors:
        raise QuiresmithError("; ".join(errors))
    return files


def prose_lines(text: str):
    """``(line number, line)`` for each line outside fenced code, with code spans blanked.

    >>> list(prose_lines("a `NDCG@10` b\\n```\\nx = f[0](1)\\n```\\nc"))
    [(1, 'a   b'), (5, 'c')]
    """
    closer = None
    for n, line in enumerate(text.splitlines(), start=1):
        if closer:
            if closer.match(line):
                closer = None
            continue
        m = _FENCE.match(line)
        if m:
            mark = m.group(1)
            closer = re.compile(rf"^ {{0,3}}{re.escape(mark[0])}{{{len(mark)},}}\s*$")
            continue
        yield n, _CODE_SPAN.sub(" ", line)


def _md_files(project: Path, dirs: list[str]) -> list[Path]:
    out = []
    for d in dirs:
        out += sorted((project / d).rglob("*.md"))
    return out


def _citations(text: str) -> set[str]:
    """Citation keys in the prose of ``text`` (Pandoc syntax: ``[@key]``, ``[see @a; -@b]``).

    >>> sorted(_citations("As [@doe2020] and [see -@roe, p. 2]. NDCG@10, `[@code]`, [a@b.org]"))
    ['doe2020', 'roe']
    """
    keys = set()
    prose = "\n".join(line for _, line in prose_lines(text))
    for match in re.finditer(r"\[([^\]]*@[^\]]*)\]", prose):
        keys |= set(_CITE_KEY.findall(match.group(1)))
    return {k.rstrip(".:") for k in keys}


def lint_notes(
    project: str | Path = ".", *, settings: dict | None = None
) -> list[dict]:
    """Findings for notes, links and citations."""
    project = Path(project)
    settings = (settings or load_settings(project)).get("notes", {})
    note_files = _md_files(project, settings.get("dirs", ["notes"]))
    sources = _md_files(project, settings.get("link_sources", ["chapters", "notes"]))
    out: list[dict] = []
    ids: dict[str, str] = {}
    for path in note_files:
        rel = rel_posix(path, project)
        meta, _ = split_front_matter(path.read_text(encoding="utf-8"))
        nid = meta.get("id")
        if not nid:
            out.append(
                finding(
                    "error", "note-id", "note has no `id` in its front matter", file=rel
                )
            )
        elif nid in ids:
            out.append(
                finding(
                    "error",
                    "note-id-duplicate",
                    f"id {nid!r} is also used by {ids[nid]}",
                    file=rel,
                )
            )
        else:
            ids[str(nid)] = rel
    keys_path = project / "sources" / "sources.json"
    try:
        keys = (
            {i.get("id") for i in json.loads(keys_path.read_text(encoding="utf-8"))}
            if keys_path.exists()
            else None
        )
    except ValueError:
        out.append(
            finding(
                "error",
                "sources-json",
                "sources/sources.json is not valid JSON",
                file="sources/sources.json",
            )
        )
        keys = None
    inbound: set[Path] = set()
    for path in sorted(set(sources) | set(note_files)):
        rel = rel_posix(path, project)
        text = path.read_text(encoding="utf-8")
        for n, line in prose_lines(text):
            for target in _LINK.findall(line):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                file_part = target.split("#", 1)[0]
                if not file_part:
                    continue
                resolved = (path.parent / file_part).resolve()
                if not resolved.exists():
                    out.append(
                        finding(
                            "error",
                            "link-broken",
                            f"link to {target} does not resolve",
                            file=rel,
                            line=n,
                        )
                    )
                elif resolved != path.resolve():
                    inbound.add(resolved)
        if keys is not None:
            for key in sorted(_citations(text) - keys):
                out.append(
                    finding(
                        "error",
                        "cite-unknown",
                        f"citation @{key} is not in sources/sources.json",
                        file=rel,
                    )
                )
    for path in note_files:
        if path.resolve() not in inbound:
            out.append(
                finding(
                    "warning",
                    "note-orphan",
                    "no chapter or note links to this note",
                    file=rel_posix(path, project),
                )
            )
    return out


def lint(
    path: str = ".",
    *,
    settings: dict | None = None,
    render: Any = DEFAULT_RENDER,
) -> dict:
    """Run every check on the project at ``path`` and return one report.

    ``render`` is the book kit (default bindmark); its ``lint`` gets the settings'
    ``figures:`` section as ``thresholds`` and the project's ``theme:``. The report
    holds the findings and, under ``chapters``, the kit's statistics for each chapter
    in reading order (``{"file", "stats"}``).
    """
    project = Path(path).resolve()
    config = project_config(project)
    settings = settings or load_settings(project)
    chapters, chapter_findings = chapter_plan(project, config)
    try:
        theme = theme_path(project, config)
    except QuiresmithError as e:
        chapter_findings.append(
            finding("error", "theme-missing", str(e), file=CONFIG_FILE)
        )
        theme = None
    kit = lint_kit(
        chapters,
        project=project,
        editions=project / "editions.yaml",
        thresholds=settings.get("figures") or None,
        theme=theme,
        render=render,
    )
    parts: dict[str, list[dict]] = {
        "chapters": chapter_findings,
        "notes": lint_notes(project, settings=settings),
        "claims": _claims.check(project, settings=settings)["findings"],
        "kit": kit["findings"],
    }
    findings = [dict(f, part=name) for name, fs in parts.items() for f in fs]
    return report(findings, chapters=kit["chapters"])
