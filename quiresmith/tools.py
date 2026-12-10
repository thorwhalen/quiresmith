"""The verbs quiresmith offers, as plain functions: the single list every surface is made from.

The command line (:mod:`quiresmith.__main__`) is generated from :data:`COMMANDS`; an
MCP or HTTP surface would wrap the same functions. Each takes a project path first
and returns plain data (dicts and lists), so a surface only has to print or serialize.
Seam arguments (``runner``, ``render``, ``kit``, ...) are for Python callers and
are hidden from the command line.
"""

from __future__ import annotations

from . import claims as _claims
from . import repomap, seeding, team
from .build import build
from .check import check
from .install import install_skills
from .labels import labels
from .lint import lint
from .scaffold import init, sync

__all__ = [
    "COMMANDS",
    "HIDDEN",
    "map_",
    "team_render",
    "team_upgrade",
    "team_check",
    "team_add",
    "team_retire",
    "claims_check",
    "claims_seed",
]


def map_(path: str = ".", *, check: bool = False) -> dict:
    """Write the map tables into AGENTS.md from map.yaml; with --check, only compare."""
    return repomap.check_map(path) if check else repomap.write_map(path)


def team_render(
    path: str = ".", *, role: list[str] | None = None, force: bool = False
) -> dict:
    """Render role agents and project skills from the package bases and team/overlays/."""
    return team.render(path, roles=role, force=force)


def team_upgrade(
    path: str = ".", *, role: list[str] | None = None, force: bool = False
) -> dict:
    """Render roles and skills from the installed base and move their pinned versions."""
    return team.upgrade(path, roles=role, force=force)


def team_check(path: str = ".") -> dict:
    """Report hand-edited generated files, overlay problems and roles behind the installed base."""
    return team.check(path)


def team_add(
    role: str,
    text: str = "",
    *,
    path: str = ".",
    kind: str = "add",
    heading: str | None = None,
    quote: str | None = None,
    reason: str = "",
    origin: str = "",
    cls: str = "instance",
    by: str = "team-skill",
) -> dict:
    """Add one overlay item to ROLE (kind add|override|remove), with its reason and origin."""
    return team.add(
        role, text, project=path, kind=kind, heading=heading, quote=quote,
        reason=reason, origin=origin, cls=cls, by=by,
    )  # fmt: skip


def team_retire(
    role: str,
    item_id: str,
    *,
    path: str = ".",
    reason: str = "",
    by: str = "team-skill",
) -> dict:
    """Retire one overlay item of ROLE."""
    return team.retire(role, item_id, project=path, reason=reason, by=by)


def claims_check(path: str = ".", *, commit: str | None = None) -> dict:
    """Check the claim ledgers' data rules; with --commit REV, check that commit's change rule."""
    if commit:
        return _claims.check_commit(path, rev=commit)
    return _claims.check(path)


def claims_seed(stem: str, *, path: str = ".", written_by: str = "main") -> dict:
    """Add unchecked ledger rows for the numbered citations of chapters/STEM.md."""
    return seeding.seed(stem, path=path, written_by=written_by)


#: The command tree. A callable is a command; a mapping is a group.
COMMANDS = {
    "check": check,
    "init": init,
    "sync": sync,
    "labels": labels,
    "map": map_,
    "team": {
        "render": team_render,
        "upgrade": team_upgrade,
        "check": team_check,
        "add": team_add,
        "retire": team_retire,
    },
    "claims": {"check": claims_check, "seed": claims_seed},
    "lint": lint,
    "build": build,
    "install-skills": install_skills,
}

#: Keyword arguments that are not command-line options: the seams (``render``,
#: ``runner``, ``template``, ``install``), the merged ``settings``, and test hooks
#: (``which``, ``find_module``, ``roles_dir``, ``skills_dir``).
HIDDEN = (
    "render",
    "runner",
    "template",
    "install",
    "settings",
    "which",
    "find_module",
    "roles_dir",
    "skills_dir",
)
