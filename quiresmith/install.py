"""``quiresmith install-skills``: put the bootstrap skill where Claude Code finds it before any project exists.

Only ``quiresmith-setup`` is installed at user level (ADR 0002): every other skill
is rendered into each project by ``quiresmith team render``, so it travels with the
repository. The skill folder is **copied**, not linked, with the installing version
written into its front matter, and overwritten on each install: a copy has a
version, and a link into a virtual environment breaks when the environment goes.

This is the default of the ``install=`` seam; a Claude Code plugin, or the ``skill``
package's copy-or-link install into other hosts, are its named replacements.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from .util import data_path, join_front_matter, package_version, split_front_matter

__all__ = ["install_skills", "default_home", "USER_SKILLS"]

#: The skills installed at user level.
USER_SKILLS = ("quiresmith-setup",)


def default_home() -> Path:
    """The Claude Code home: ``$CLAUDE_CONFIG_DIR`` when set, else ``~/.claude``."""
    configured = os.environ.get("CLAUDE_CONFIG_DIR")
    return (
        Path(configured).expanduser() if configured else Path("~/.claude").expanduser()
    )


def _stamped(src: Path, version: str) -> str:
    meta, body = split_front_matter(src.read_text(encoding="utf-8"))
    meta.setdefault("metadata", {})
    meta["metadata"] = {**meta["metadata"], "quiresmith-version": version}
    return join_front_matter(meta, body)


def install_skills(
    *, home: str | None = None, force: bool = False, dry_run: bool = False
) -> list[dict]:
    """Copy the user-level skills into ``home``/skills. Idempotent: ``ok`` when already current.

    A folder of the same name that quiresmith did not install is reported as
    ``conflict`` and left alone, unless ``force``.
    """
    root = Path(home).expanduser() if home else default_home()
    version = package_version()
    rows = []
    for name in USER_SKILLS:
        src = data_path("skills", name)
        dest = root / "skills" / name
        target = dest / "SKILL.md"
        wanted = _stamped(src / "SKILL.md", version)
        linked = dest.is_symlink()
        current = (
            target.read_text(encoding="utf-8")
            if target.is_file() and not linked
            else None
        )
        ours = linked or current is None or "quiresmith-version" in current
        if current == wanted:
            action = "ok"
        elif dest.exists() and not ours and not force:
            action = "conflict"
        else:
            action = "update" if dest.exists() or linked else "install"
        if action in ("install", "update") and not dry_run:
            if linked:
                dest.unlink()  # an earlier link install: removes the link, not its target
            dest.mkdir(parents=True, exist_ok=True)
            for extra in src.rglob("*"):
                if extra.is_file() and extra.name != "SKILL.md":
                    (dest / extra.relative_to(src)).parent.mkdir(
                        parents=True, exist_ok=True
                    )
                    shutil.copy2(extra, dest / extra.relative_to(src))
            target.write_text(wanted, encoding="utf-8")
        rows.append(
            {"skill": name, "action": action, "path": str(dest), "version": version}
        )
    return rows
