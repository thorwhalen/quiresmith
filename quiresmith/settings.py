"""One loader for a project's settings: the package's defaults with the project's overrides laid over them.

A project's own settings live in ``.quiresmith.yaml`` (which also records the answers
given at setup). Two sections override package data:

- ``checks:`` is merged key by key over ``data/checks.yaml`` (thresholds and limits
  of every check; its ``figures:`` section goes to bindmark's figure lint);
- ``labels:`` is merged **by name** with ``data/labels.yaml``: an entry with a known
  name replaces the fields it gives, an entry with a new name is added. The project
  never has to copy the package's list.

Two more keys shape the build:

- ``chapters:`` is the reading order, a list of file names in ``chapters/``
  (:func:`quiresmith.lint.chapter_files`); without it, the book kit's order applies
  (front-matter ``order``, then natural name order);
- ``theme:`` is a tokens file (or a stylesheet) for the book kit, relative to the
  project root (:func:`theme_path`).

Every check takes the merged result through one ``settings`` argument, so a caller
can also hand one in directly.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from .util import QuiresmithError, data_path, read_yaml

__all__ = [
    "CONFIG_FILE",
    "project_config",
    "load_settings",
    "label_set",
    "routes",
    "merge",
    "theme_path",
]

#: The project's own settings file, at its root.
CONFIG_FILE = ".quiresmith.yaml"


def merge(base: Any, over: Any) -> Any:
    """``over`` laid over ``base``: mappings merge key by key, anything else is replaced.

    >>> merge({"a": {"x": 1, "y": 2}, "b": 1}, {"a": {"y": 3}})
    {'a': {'x': 1, 'y': 3}, 'b': 1}
    """
    if isinstance(base, dict) and isinstance(over, dict):
        out = dict(base)
        for key, value in over.items():
            out[key] = (
                merge(base.get(key), value) if key in base else copy.deepcopy(value)
            )
        return out
    return copy.deepcopy(over)


def project_config(project: str | Path | None) -> dict:
    """The project's ``.quiresmith.yaml`` as a mapping (empty when there is none)."""
    if project is None:
        return {}
    config = read_yaml(Path(project) / CONFIG_FILE, {}) or {}
    if not isinstance(config, dict):
        raise QuiresmithError(f"{CONFIG_FILE} must be a mapping")
    return config


def load_settings(project: str | Path | None = None) -> dict:
    """The check settings: ``data/checks.yaml`` with the project's ``checks:`` over it."""
    base = read_yaml(data_path("checks.yaml"), {}) or {}
    return merge(base, project_config(project).get("checks") or {})


def label_set(project: str | Path | None = None) -> list[dict]:
    """The kinds of work: the package's labels merged by name with the project's ``labels:``.

    >>> [e["name"] for e in label_set()][:3]
    ['idea', 'research', 'verify']
    """
    base = (read_yaml(data_path("labels.yaml"), {}) or {}).get("labels") or []
    over = project_config(project).get("labels") or []
    if not isinstance(over, list) or not all(
        isinstance(e, dict) and e.get("name") for e in over
    ):
        raise QuiresmithError(
            f"`labels:` in {CONFIG_FILE} must be a list of entries with a `name`"
        )
    by_name = {e["name"]: dict(e) for e in base}
    for entry in over:
        by_name[entry["name"]] = {**by_name.get(entry["name"], {}), **entry}
    return list(by_name.values())


def routes(
    project: str | Path | None = None, *, labels: list[dict] | None = None
) -> dict:
    """``{kind: {to, then}}`` for every label that carries a route."""
    entries = labels if labels is not None else label_set(project)
    return {e["name"]: dict(e["route"]) for e in entries if e.get("route")}


def theme_path(project: str | Path, config: dict | None = None) -> Path | None:
    """The project's ``theme:`` file (relative to the project root), or ``None`` when unset.

    Raises :class:`~quiresmith.util.QuiresmithError` when the file is named but missing.
    """
    config = project_config(project) if config is None else config
    value = config.get("theme")
    if not value:
        return None
    path = Path(project) / str(value)
    if not path.is_file():
        raise QuiresmithError(
            f"`theme:` in {CONFIG_FILE} names a missing file: {value}"
        )
    return path
