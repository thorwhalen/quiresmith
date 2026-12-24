"""Shared helpers: package data, YAML and front matter, file writes, and the runner seam.

Everything here is used by more than one module. The ``runner`` is the one way the
package reaches external programs (``gh``, ``git``): a callable taking an argument
list and returning an object with ``returncode``, ``stdout`` and ``stderr``, so a
test or a caller can swap it without patching ``subprocess``.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import subprocess
from collections.abc import Callable, Iterable, Sequence
from importlib import resources
from pathlib import Path
from typing import Any

import yaml

__all__ = [
    "DATA",
    "QuiresmithError",
    "Runner",
    "data_path",
    "read_yaml",
    "dump_yaml",
    "split_front_matter",
    "join_front_matter",
    "sha256_text",
    "append_jsonl",
    "read_jsonl",
    "rel_posix",
    "subprocess_runner",
    "utc_now",
    "package_version",
    "finding",
    "report",
]


class QuiresmithError(Exception):
    """An expected failure: what was asked cannot be done. Shown as one line."""


#: The package's data folder: labels, routes, roles, skills, templates.
DATA = resources.files("quiresmith") / "data"

#: How external programs are run: ``runner(argv) -> CompletedProcess``-like.
Runner = Callable[[Sequence[str]], Any]


def data_path(*parts: str) -> Path:
    """Path of a file or folder in the package data.

    >>> data_path("labels.yaml").name
    'labels.yaml'
    """
    return Path(str(DATA.joinpath(*parts)))


def read_yaml(path: str | Path, default: Any = None) -> Any:
    """Parse a YAML file; ``default`` when it does not exist or is empty."""
    path = Path(path)
    if not path.exists():
        return default
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    return default if value is None else value


def dump_yaml(value: Any) -> str:
    """YAML text that keeps key order and reads like a person wrote it.

    >>> dump_yaml({"b": 1, "a": [1, 2]})
    'b: 1\\na:\\n- 1\\n- 2\\n'
    """
    return yaml.safe_dump(
        value, sort_keys=False, allow_unicode=True, default_flow_style=False, width=1000
    )


def split_front_matter(text: str) -> tuple[dict, str]:
    """``(front matter, body)`` of a Markdown text; ``({}, text)`` when it has none.

    >>> split_front_matter("---\\nname: x\\n---\\nbody\\n")
    ({'name': 'x'}, 'body\\n')
    """
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end < 0:
        if text.rstrip().endswith("\n---"):
            end = text.rstrip().rfind("\n---")
            meta = yaml.safe_load(text[4:end]) or {}
            return meta, ""
        return {}, text
    meta = yaml.safe_load(text[4:end]) or {}
    return meta, text[end + len("\n---\n") :]


def join_front_matter(meta: dict, body: str) -> str:
    """Inverse of :func:`split_front_matter`."""
    return f"---\n{dump_yaml(meta)}---\n{body}"


def sha256_text(text: str) -> str:
    """Hex SHA-256 of a text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def utc_now() -> str:
    """The current UTC time, to the second, ISO 8601 with a ``Z``."""
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def append_jsonl(path: str | Path, rows: Iterable[dict]) -> int:
    """Append rows to a JSON Lines file (created if missing). Returns how many."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows)
    with path.open("a", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return len(rows)


def read_jsonl(path: str | Path) -> list[tuple[int, Any]]:
    """``(line number, parsed row)`` for each non-blank line.

    A line that is not JSON yields ``(n, ValueError)`` instead of raising, so a
    checker can report every bad line at once.
    """
    out: list[tuple[int, Any]] = []
    for n, line in enumerate(
        Path(path).read_text(encoding="utf-8").splitlines(), start=1
    ):
        if not line.strip():
            continue
        try:
            out.append((n, json.loads(line)))
        except ValueError as e:
            out.append((n, ValueError(str(e))))
    return out


def rel_posix(path: str | Path, root: str | Path) -> str:
    """``path`` relative to ``root`` in POSIX form, so reports read the same on every OS.

    A path outside ``root`` is returned whole, still with forward slashes.

    >>> rel_posix("/p/notes/a.md", "/p")
    'notes/a.md'
    >>> rel_posix("/elsewhere/b.md", "/p")
    '/elsewhere/b.md'
    """
    path, root = Path(path), Path(root)
    for p, r in ((path, root), (path.resolve(), root.resolve())):
        try:
            return p.relative_to(r).as_posix()
        except ValueError:
            continue
    return path.as_posix()


def subprocess_runner(argv: Sequence[str], *, cwd: str | Path | None = None) -> Any:
    """The default runner: run ``argv``, capture text output, never raise on status."""
    return subprocess.run(
        list(argv),
        cwd=cwd,
        capture_output=True,
        encoding="utf-8",  # what git writes, whatever the locale
        errors="surrogateescape",  # a name that is not UTF-8 goes back to git unchanged
        check=False,
    )


def package_version() -> str:
    """The installed quiresmith version, or ``0+unknown`` from a bare checkout."""
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version("quiresmith")
    except PackageNotFoundError:
        return "0+unknown"


def finding(level: str, rule: str, message: str, **where: Any) -> dict:
    """One check result: ``level`` is ``error``, ``warning`` or ``note``.

    >>> finding("error", "id-duplicate", "two notes share id n1", file="notes/a.md")
    {'level': 'error', 'rule': 'id-duplicate', 'message': 'two notes share id n1', 'file': 'notes/a.md'}
    """
    return {"level": level, "rule": rule, "message": message, **where}


def report(findings: list[dict], **extra: Any) -> dict:
    """A check report: ``ok`` is false when any finding is an error."""
    return {
        "ok": not any(f["level"] == "error" for f in findings),
        "errors": sum(f["level"] == "error" for f in findings),
        "warnings": sum(f["level"] == "warning" for f in findings),
        **extra,
        "findings": findings,
    }
