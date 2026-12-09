"""``quiresmith lint``: the project's checks in one report.

Three parts, each a list of findings:

- **notes** (here): every note has an ``id`` in its front matter, ids are unique,
  relative Markdown links resolve, every note is linked from a chapter or another
  note (orphans are warnings), and every ``[@key]`` citation is in
  ``sources/sources.json``;
- **claims**: :func:`quiresmith.claims.check`;
- **editions, cut markers and figures**: delegated to the book kit through the
  ``kit=`` seam (default :func:`quiresmith.kit.bindmark_lint`). Without bindmark this
  part is one warning, and the rest still runs.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from pathlib import Path

from . import claims as _claims
from .kit import KIT_MISSING, bindmark_lint
from .util import (
    QuiresmithError,
    data_path,
    finding,
    read_yaml,
    report,
    split_front_matter,
)

__all__ = ["lint", "lint_notes", "chapter_files"]

_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def chapter_files(project: str | Path) -> list[Path]:
    """The chapter sources, in file-name order (``chapters/*.md``)."""
    return sorted((Path(project) / "chapters").glob("*.md"))


def _md_files(project: Path, dirs: list[str]) -> list[Path]:
    out = []
    for d in dirs:
        out += sorted((project / d).rglob("*.md"))
    return out


def _citations(text: str) -> set[str]:
    keys = set()
    for match in re.finditer(r"\[([^\]]*@[^\]]*)\]", text):
        keys |= set(re.findall(r"@([A-Za-z0-9_:.\-]+)", match.group(1)))
    return {k.rstrip(".:") for k in keys}


def lint_notes(project: str | Path = ".") -> list[dict]:
    """Findings for notes, links and citations."""
    project = Path(project)
    settings = read_yaml(data_path("checks.yaml"), {}).get("notes", {})
    note_files = _md_files(project, settings.get("dirs", ["notes"]))
    sources = _md_files(project, settings.get("link_sources", ["chapters", "notes"]))
    out: list[dict] = []
    ids: dict[str, str] = {}
    for path in note_files:
        rel = str(path.relative_to(project))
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
        rel = str(path.relative_to(project))
        text = path.read_text(encoding="utf-8")
        for n, line in enumerate(text.splitlines(), start=1):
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
                    file=str(path.relative_to(project)),
                )
            )
    return out


def lint(
    path: str = ".",
    *,
    kit: Callable[..., list[dict]] | None = None,
) -> dict:
    """Run every check on the project at ``path`` and return one report.

    ``kit`` is the edition and figure checker; the default is bindmark's.
    """
    project = Path(path).resolve()
    parts: dict[str, list[dict]] = {"notes": lint_notes(project)}
    parts["claims"] = _claims.check(project)["findings"]
    kit = kit or bindmark_lint
    try:
        parts["kit"] = kit(
            chapter_files(project), project=project, editions=project / "editions.yaml"
        )
    except QuiresmithError as e:
        level = "warning" if str(e) == KIT_MISSING else "error"
        parts["kit"] = [finding(level, "kit", str(e))]
    findings = [dict(f, part=name) for name, fs in parts.items() for f in fs]
    return report(findings)
