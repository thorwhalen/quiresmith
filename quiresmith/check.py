"""``quiresmith check``: is this machine ready, and if not, exactly what to run.

The requirement list is data (``data/requirements.yaml``): each entry has a level
(``required``, ``recommended``, ``optional``), why it is needed and the command or
page that fixes it. Programs are found with ``which`` and ``gh`` login is asked of
``gh auth status``; both are keyword arguments so a test can answer for them.
"""

from __future__ import annotations

import importlib.util
import shutil
import sys
from collections.abc import Callable

from .util import Runner, data_path, read_yaml, subprocess_runner

__all__ = ["check", "requirements"]


def requirements() -> list[dict]:
    """The requirement entries shipped with the package."""
    return read_yaml(data_path("requirements.yaml"), [])


def _version_tuple(text: str) -> tuple[int, ...]:
    return tuple(int(p) for p in text.split(".") if p.isdigit())


def check(
    *,
    which: Callable[[str], str | None] = shutil.which,
    runner: Runner = subprocess_runner,
    find_module: Callable[[str], object] = importlib.util.find_spec,
) -> dict:
    """Check the programs and packages quiresmith needs; say how to fix what is missing.

    Returns ``{"ok": bool, "checks": [{name, level, ok, detail, why, fix}]}``.
    ``ok`` is false only when a ``required`` entry fails. ``runner`` is the seam for
    external programs; ``which`` and ``find_module`` are test hooks.
    """

    def probe(name: str, entry: dict) -> tuple[bool, str]:
        if name == "python":
            have = ".".join(map(str, sys.version_info[:3]))
            need = entry.get("min_version", "3.10")
            return sys.version_info[:3] >= _version_tuple(
                need
            ), f"{have} (need {need}+)"
        if name == "gh-auth":
            if not which("gh"):
                return False, "gh is not installed"
            done = runner(["gh", "auth", "status"])
            text = (done.stdout or "") + (done.stderr or "")
            first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
            return done.returncode == 0, first or f"exit {done.returncode}"
        if name in {"bindmark"}:
            found = find_module(name) is not None
            return found, "importable" if found else "not importable"
        path = which(name)
        return bool(path), path or "not found on PATH"

    rows = []
    for entry in requirements():
        name = entry["name"]
        ok, detail = probe(name, entry)
        rows.append(
            {
                "name": name,
                "level": entry.get("level", "optional"),
                "ok": ok,
                "detail": detail,
                "why": entry.get("why", ""),
                "fix": "" if ok else entry.get("fix", ""),
            }
        )
    failed_required = [
        r["name"] for r in rows if r["level"] == "required" and not r["ok"]
    ]
    return {"ok": not failed_required, "missing": failed_required, "checks": rows}
