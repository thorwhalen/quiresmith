"""The one place quiresmith talks to the book kit, ``bindmark``.

``build`` and the edition, cut and figure parts of ``lint`` are bindmark's work
(ADR 0002, decision 4); quiresmith only finds the project's chapters, its title and
its ``editions.yaml``, and hands them over. bindmark is imported lazily, inside each
function, so every other command works without it, and a missing kit is one clear
message instead of an import error at start-up.

Each bindmark function is looked up first on the top-level package, then in the
module that defines it, so this adapter survives bindmark re-exporting its API.
These two functions are the defaults of the ``render=`` and ``kit=`` seams of
:func:`quiresmith.build.build` and :func:`quiresmith.lint.lint`.
"""

from __future__ import annotations

import importlib
from collections.abc import Callable
from pathlib import Path
from typing import Any

from .util import QuiresmithError, finding

__all__ = [
    "kit_function",
    "default_editions_text",
    "bindmark_render",
    "bindmark_lint",
    "KIT_MISSING",
]

KIT_MISSING = "bindmark is not installed: `pip install bindmark` (it builds editions and checks editions and figures)"


def kit_function(name: str, *modules: str) -> Callable[..., Any] | None:
    """``bindmark.<name>``, else ``<module>.<name>`` for the first module that has it."""
    try:
        top = importlib.import_module("bindmark")
    except ImportError as e:
        raise QuiresmithError(KIT_MISSING) from e
    if callable(getattr(top, name, None)):
        return getattr(top, name)
    for module in modules:
        try:
            fn = getattr(importlib.import_module(module), name, None)
        except ImportError:
            continue
        if callable(fn):
            return fn
    return None


def default_editions_text() -> str:
    """The default ``editions.yaml`` for a new project: bindmark's own, else quiresmith's copy.

    bindmark owns the format; the copy in quiresmith's data is only for scaffolding a
    project on a machine without the kit.
    """
    from importlib import resources

    from .util import data_path

    try:
        return (
            resources.files("bindmark")
            .joinpath("data", "editions.yaml")
            .read_text(encoding="utf-8")
        )
    except (ImportError, FileNotFoundError, OSError):
        return data_path("editions.yaml").read_text(encoding="utf-8")


def _need(name: str, *modules: str) -> Callable[..., Any]:
    fn = kit_function(name, *modules)
    if fn is None:
        raise QuiresmithError(
            f"this bindmark has no {name}(); upgrade it: pip install -U bindmark"
        )
    return fn


def bindmark_render(
    chapters: list[Path],
    *,
    out: Path,
    edition: str,
    cut: str,
    title: str,
    summary: str = "",
    editions: Path | None = None,
) -> dict:
    """Build one edition of the given chapters into ``out`` with bindmark."""
    editions_arg = str(editions) if editions and Path(editions).exists() else None
    if edition == "agent":
        build_agent = _need("build_agent_edition", "bindmark.agent")
        done = build_agent(
            chapters,
            out_dir=out,
            title=title,
            summary=summary,
            cut=cut,
            editions=editions_arg,
        )
        return {
            "edition": edition,
            "cut": cut,
            "out": str(out),
            **{k: _plain(v) for k, v in done.items()},
        }
    build_chapter = _need("build_chapter", "bindmark.render")
    build_book = _need("build_book", "bindmark.render")
    stems = [p.stem for p in chapters]
    pages = []
    for path in chapters:
        try:
            pages.append(
                str(
                    build_chapter(
                        path,
                        out_dir=out,
                        edition=edition,
                        cut=cut,
                        editions=editions_arg,
                        stems=stems,
                    )
                )
            )
        except Exception as e:  # a private file in the public cut is skipped, not built
            if type(e).__name__ == "PrivateFileError":
                continue
            raise
    book = build_book(
        chapters,
        out=out / "book.html",
        title=title,
        subtitle=summary,
        edition=edition,
        cut=cut,
        editions=editions_arg,
    )
    return {
        "edition": edition,
        "cut": cut,
        "out": str(out),
        "chapters": pages,
        "book": str(book),
    }


def _plain(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, list):
        return [_plain(v) for v in value]
    return value


def bindmark_lint(
    chapters: list[Path], *, project: Path, editions: Path | None = None
) -> list[dict]:
    """Edition, cut and figure findings for the chapters, from bindmark's own checks.

    Every chapter is parsed against the editions vocabulary (an unknown role is an
    error) and scanned for unbalanced private or public markers. When bindmark ships a
    figure lint (``lint`` or ``figure_lint``), its findings are added as they come.
    """
    editions_arg = str(editions) if editions and Path(editions).exists() else None
    parse_blocks = _need("parse_blocks", "bindmark.editions")
    find_spans = kit_function("find_spans", "bindmark.cut")
    out: list[dict] = []
    for path in chapters:
        rel = (
            str(path.relative_to(project))
            if path.is_relative_to(project)
            else str(path)
        )
        text = path.read_text(encoding="utf-8")
        try:
            parse_blocks(text, editions=editions_arg, source=rel)
        except ValueError as e:
            out.append(finding("error", "edition", str(e), file=rel))
        if find_spans is not None:
            try:
                find_spans(text, source=rel)
            except ValueError as e:
                out.append(finding("error", "cut-markers", str(e), file=rel))
    figure_lint = kit_function(
        "figure_lint", "bindmark.lint", "bindmark.figlint"
    ) or kit_function("lint", "bindmark.lint")
    if figure_lint is None:
        out.append(
            finding(
                "note",
                "figure-lint",
                "this bindmark has no figure lint yet; figure checks skipped",
            )
        )
        return out
    try:
        results = figure_lint(chapters, editions=editions_arg)
    except TypeError:
        results = figure_lint(chapters)
    for r in results or []:
        out.append(_as_finding(r))
    return out


def _as_finding(r: Any) -> dict:
    if isinstance(r, dict):
        d = dict(r)
    else:
        d = {
            k: getattr(r, k)
            for k in ("level", "rule", "message", "file", "line")
            if hasattr(r, k)
        }
    d.setdefault("level", "warning")
    d.setdefault("rule", "figure")
    d.setdefault("message", str(r))
    return d
