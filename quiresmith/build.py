"""``quiresmith build``: one edition of the project, rendered by the book kit.

quiresmith gathers what bindmark needs (the chapter files in reading order, the
title and ``theme:`` from ``.quiresmith.yaml``, the project's ``editions.yaml``) and hands them to one ``bindmark.build`` call (the ``render=`` seam, default the
:mod:`bindmark` module; see :mod:`quiresmith.kit`), which owns the output layout
``build/<cut>/{human,agent}/``, the private-file skip and the fail-closed cut checks.

One rule is quiresmith's own: a **public** cut is refused while any claim in a
chapter it would publish is ``unsupported`` (ADR 0004). ``unchecked`` claims are
counted in the result, not blocking.
"""

from __future__ import annotations

from typing import Any
from pathlib import Path

from .claims import check as check_claims
from .kit import DEFAULT_RENDER, EDITION_OUTPUTS, build_outputs
from .lint import chapter_files
from .settings import project_config, theme_path
from .util import QuiresmithError, read_jsonl

__all__ = ["build", "EDITIONS", "CUTS"]

EDITIONS = ("human", "agent")  # or None: both
CUTS = ("full", "public")


def _claim_rows(project: Path, chapters: list[Path]) -> list[dict]:
    rows = []
    for ch in chapters:
        ledger = project / "claims" / f"{ch.stem}.jsonl"
        if ledger.exists():
            rows += [r for _, r in read_jsonl(ledger) if isinstance(r, dict)]
    return rows


def build(
    path: str = ".",
    *,
    edition: str | None = None,
    cut: str = "full",
    out: str | None = None,
    render: Any = DEFAULT_RENDER,
) -> dict:
    """Build ``edition`` (``human``, ``agent``, or both when omitted) in ``cut`` (``full`` or ``public``).

    Writes ``build/<cut>/human/`` and ``build/<cut>/agent/`` (bindmark's layout) unless
    ``out`` names another folder.
    """
    if edition not in EDITION_OUTPUTS:
        raise QuiresmithError(f"edition must be one of {EDITIONS}, got {edition!r}")
    if cut not in CUTS:
        raise QuiresmithError(f"cut must be one of {CUTS}, got {cut!r}")
    project = Path(path).resolve()
    config = project_config(project)
    chapters = chapter_files(project, config)
    if not chapters:
        raise QuiresmithError(f"no chapters in {project / 'chapters'}")
    rows = _claim_rows(project, chapters)
    counts = {
        s: sum(r.get("status") == s for r in rows) for s in ("unchecked", "unsupported")
    }
    if cut == "public":
        if counts["unsupported"]:
            bad = sorted(
                r.get("id", "?") for r in rows if r.get("status") == "unsupported"
            )
            raise QuiresmithError(
                f"the public cut is refused: unsupported claims {', '.join(bad)}"
            )
        if not check_claims(project)["ok"]:
            raise QuiresmithError(
                "the public cut is refused: `quiresmith claims check` reports errors"
            )
    result = build_outputs(
        chapters,
        out_dir=Path(out) if out else project / "build" / cut,
        cut=cut,
        edition=edition,
        title=config.get("title") or project.name,
        summary=config.get("summary", ""),
        editions=project / "editions.yaml",
        theme=theme_path(project, config),
        render=render,
    )
    return {"ok": True, "claims": counts, **result}
