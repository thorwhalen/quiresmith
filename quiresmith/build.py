"""``quiresmith build``: one edition of the project, rendered by the book kit.

quiresmith gathers what bindmark needs (the chapter files, the title from
``.quiresmith.yaml``, the project's ``editions.yaml``) and picks the output folder
(``build/<cut>/<edition>/``). Rendering is the ``render=`` seam, whose default is
:func:`quiresmith.kit.bindmark_render`; Pandoc, Typst or Quarto would replace it.

One rule is quiresmith's own: a **public** cut is refused while any claim in a
chapter it would publish is ``unsupported`` (ADR 0004). ``unchecked`` claims are
counted in the result, not blocking.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from .claims import check as check_claims
from .kit import bindmark_render
from .lint import chapter_files
from .util import QuiresmithError, read_jsonl, read_yaml

__all__ = ["build", "EDITIONS", "CUTS"]

EDITIONS = ("human", "agent")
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
    edition: str = "human",
    cut: str = "full",
    out: str | None = None,
    render: Callable[..., dict] | None = None,
) -> dict:
    """Build ``edition`` (``human`` or ``agent``) in ``cut`` (``full`` or ``public``)."""
    if edition not in EDITIONS:
        raise QuiresmithError(f"edition must be one of {EDITIONS}, got {edition!r}")
    if cut not in CUTS:
        raise QuiresmithError(f"cut must be one of {CUTS}, got {cut!r}")
    project = Path(path).resolve()
    chapters = chapter_files(project)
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
        ledger_report = check_claims(project)
        if not ledger_report["ok"]:
            raise QuiresmithError(
                "the public cut is refused: `quiresmith claims check` reports errors"
            )
    config = read_yaml(project / ".quiresmith.yaml", {}) or {}
    target = Path(out) if out else project / "build" / cut / edition
    render = render or bindmark_render
    result = render(
        chapters,
        out=target,
        edition=edition,
        cut=cut,
        title=config.get("title") or project.name,
        summary=config.get("summary", ""),
        editions=project / "editions.yaml",
    )
    return {"ok": True, "claims": counts, **result}
