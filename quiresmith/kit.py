"""The one place quiresmith talks to the book kit, ``bindmark``.

``build`` and the edition, cut and figure parts of ``lint`` are bindmark's work
(ADR 0002, decision 4). quiresmith finds the project's chapters, title, summary,
``editions.yaml``, theme and figure thresholds, and makes one call. Which chapters a cut
holds, the private-file skip, the fail-closed checks before any write, the remnant
scan and the output layout (``build/<cut>/human/``, ``build/<cut>/agent/``) are all
bindmark's, and so is the default reading order of a folder of chapters
(:func:`chapter_order`: front-matter ``order``, then natural name order).

The ``render=`` seam of :func:`quiresmith.build.build` and :func:`quiresmith.lint.lint`
is any object with bindmark's ``build`` and ``lint`` functions; its default is the
:mod:`bindmark` module. Pandoc with Typst, or Quarto, would replace it.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .util import rel_posix

import bindmark

__all__ = [
    "DEFAULT_RENDER",
    "EDITION_OUTPUTS",
    "default_editions_text",
    "chapter_order",
    "build_outputs",
    "lint_kit",
    "as_finding",
]

#: The default of the ``render=`` seam: bindmark itself.
DEFAULT_RENDER = bindmark

#: Which of bindmark's outputs make each edition; ``None`` asks for all of them.
EDITION_OUTPUTS = {
    "human": ("chapters", "book", "print"),
    "agent": ("agent",),
    None: None,
}


def default_editions_text() -> str:
    """The editions file a new project starts from: bindmark's own (bindmark owns the format)."""
    return bindmark.default_editions_text()


def chapter_order(folder: Path) -> list[Path]:
    """The chapter files of ``folder`` in bindmark's reading order; empty when there are none.

    Front-matter ``order`` first, then natural name order (``ch2`` before ``ch10``);
    ``README.md`` and names starting with ``_`` or ``.`` are not chapters.
    """
    folder = Path(folder)
    if not folder.is_dir() or not any(folder.glob("*.md")):
        return []
    try:
        return bindmark.chapter_paths(folder)
    except FileNotFoundError:  # only non-chapter Markdown files (a README)
        return []


def _plain(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def build_outputs(
    chapters: list[Path],
    *,
    out_dir: Path,
    cut: str,
    edition: str | None,
    title: str,
    summary: str = "",
    editions: Path | None = None,
    theme: Path | None = None,
    render: Any = DEFAULT_RENDER,
) -> dict:
    """One ``render.build`` call for an edition (or all outputs); paths returned as strings.

    ``theme`` is a tokens file or stylesheet (bindmark's ``theme=``); ``None`` is the
    kit's built-in theme.
    """
    kwargs: dict[str, Any] = dict(
        out_dir=out_dir, title=title, summary=summary, cut=cut
    )
    if editions is not None and Path(editions).exists():
        kwargs["editions"] = Path(editions)
    if theme is not None:
        kwargs["theme"] = Path(theme)
    outputs = EDITION_OUTPUTS[edition]
    if outputs is not None:
        kwargs["outputs"] = outputs
    done = render.build(chapters, **kwargs)
    return {k: _plain(v) for k, v in done.items()}


def as_finding(f: dict) -> dict:
    """A bindmark finding (code, severity, path, line, message, section) in quiresmith's shape.

    >>> as_finding({"code": "density", "severity": "warning", "path": "chapters/a.md",
    ...             "line": 3, "message": "few figures", "section": "Intro"})
    {'level': 'warning', 'rule': 'density', 'message': 'few figures', 'file': 'chapters/a.md', 'line': 3, 'section': 'Intro'}
    """
    out = {
        "level": f.get("severity", "warning"),
        "rule": f.get("code", "kit"),
        "message": f.get("message", ""),
        "file": f.get("path"),
    }
    for key in ("line", "section"):
        if f.get(key) is not None:
            out[key] = f[key]
    return out


def lint_kit(
    chapters: list[Path],
    *,
    project: Path,
    editions: Path | None = None,
    thresholds: dict | None = None,
    theme: Path | None = None,
    render: Any = DEFAULT_RENDER,
) -> dict:
    """Edition, cut and figure checks of the chapters, from ``render.lint``.

    Returns ``{"findings": [...], "chapters": [{"file", "stats"}, ...]}``: the findings
    in quiresmith's shape, and the kit's per-chapter statistics (visible words,
    figures, figures per 1000 words, longest run without a visual, ...) in chapter
    order, with project-relative POSIX paths.
    """
    if not chapters:
        return {"findings": [], "chapters": []}
    kwargs: dict[str, Any] = {}
    if editions is not None and Path(editions).exists():
        kwargs["editions"] = Path(editions)
    if thresholds:
        kwargs["thresholds"] = thresholds
    if theme is not None:
        kwargs["theme"] = Path(theme)
    lint_report = render.lint(chapters, **kwargs)
    found = [as_finding(f) for f in lint_report.get("findings", [])]
    for f in found:
        if f.get("file"):
            f["file"] = rel_posix(f["file"], project)
    stats = [
        {"file": rel_posix(c["path"], project), "stats": c.get("stats") or {}}
        for c in lint_report.get("chapters", [])
        if c.get("path")
    ]
    return {"findings": found, "chapters": stats}
