"""``quiresmith install-skills``: put the bootstrap skill where Claude Code finds it before any project exists.

Only the skills in ``data/skills/`` are installed at user level (today
``quiresmith-setup``, ADR 0002); every other skill is a template in
``data/project_skills/``, rendered into each project by ``quiresmith team render`` so it
travels with the repository. Installed skills are **copies** with the installing
version written into their front matter: a copy has a version, and a link into a
virtual environment breaks when the environment goes. A copy left by an earlier
quiresmith is replaced; anything else at the same name is a ``conflict`` and is left
alone unless ``force``.

The placing is the ``install=`` seam, default the vendored
:func:`quiresmith._bundled.install_bundled`; a Claude Code plugin, or the ``skill``
package's install into other hosts, are its named replacements.
"""

from __future__ import annotations

import tempfile
from collections.abc import Callable
from pathlib import Path

from ._bundled import claude_homes, install_bundled
from .util import data_path, join_front_matter, package_version, split_front_matter

__all__ = ["install_skills", "user_skills", "STAMP_KEY"]

#: The front-matter metadata key that marks a copy as installed by quiresmith.
STAMP_KEY = "quiresmith-version"


def user_skills() -> list[str]:
    """Names of the skills installed at user level: the folders of ``data/skills/``."""
    return sorted(
        p.name for p in data_path("skills").iterdir() if (p / "SKILL.md").exists()
    )


def _stage(root: Path, version: str) -> Path:
    """A ``skills/<name>/`` tree of version-stamped copies, for the installer to place."""
    for name in user_skills():
        src = data_path("skills", name)
        dest = root / "skills" / name
        for path in src.rglob("*"):
            if path.is_file():
                target = dest / path.relative_to(src)
                target.parent.mkdir(parents=True, exist_ok=True)
                if path.name == "SKILL.md":
                    meta, body = split_front_matter(path.read_text(encoding="utf-8"))
                    meta["metadata"] = {
                        **(meta.get("metadata") or {}),
                        STAMP_KEY: version,
                    }
                    target.write_text(join_front_matter(meta, body), encoding="utf-8")
                else:
                    target.write_bytes(path.read_bytes())
    return root


def _ours(home: Path, name: str) -> bool:
    """An earlier quiresmith copy (or link) is at ``home/skills/name``: safe to replace."""
    dest = home / "skills" / name
    if dest.is_symlink():
        return "quiresmith" in str(dest.resolve())
    skill = dest / "SKILL.md"
    return skill.is_file() and STAMP_KEY in skill.read_text(encoding="utf-8")


def install_skills(
    *,
    home: str | None = None,
    force: bool = False,
    dry_run: bool = False,
    install: Callable[..., list[dict]] = install_bundled,
) -> list[dict]:
    """Copy the user-level skills into ``home`` (default: every Claude home on this machine).

    Idempotent: ``ok`` when already current. Returns one row per (home, skill).
    """
    homes = [Path(home).expanduser()] if home else claude_homes()
    version = package_version()
    rows: list[dict] = []
    with tempfile.TemporaryDirectory() as tmp:
        staged = _stage(Path(tmp), version)
        for h in homes:
            for name in user_skills():
                replace = force or _ours(h, name)
                for row in install(
                    staged,
                    homes=[h],
                    only=[name],
                    copy=True,
                    force=replace,
                    dry_run=dry_run,
                ):
                    rows.append(
                        {
                            **row,
                            "source": str(data_path("skills", name)),
                            "version": version,
                        }
                    )
    return rows
