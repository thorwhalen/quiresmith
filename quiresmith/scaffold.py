"""``quiresmith init`` and ``quiresmith sync``: lay out a project, then keep its tool-owned files current.

Every file the scaffold writes belongs to one of two classes (ADR 0002):

- **project-owned**, written once and never touched again: chapters, notes, the
  README, ``map.yaml``, ``editions.yaml``, rule files, overlays. :func:`init` creates
  such a file only when it is missing, so running it in a folder that already has
  content (adopting a manuscript) moves and overwrites nothing.
- **tool-owned**, regenerated from data by :func:`sync`: the map region of
  ``AGENTS.md``, the issue forms, the rendered agents, skills and hook.

The template is a folder (``data/template``) whose ``dot-`` prefixed names become
dot-names, with ``$title``-style placeholders filled by :class:`string.Template`.
That folder is the ``template=`` seam; Copier is its named replacement.

A ``.gitkeep`` (which only keeps an empty folder in git) is written only into a folder
that is missing or empty: an adopted folder that already holds files gets none.
"""

from __future__ import annotations

import datetime as _dt
import re
import shutil
from pathlib import Path
from string import Template

from . import repomap, team
from .kit import default_editions_text
from .labels import issue_forms
from .settings import CONFIG_FILE, label_set
from .util import (
    rel_posix,
    Runner,
    data_path,
    dump_yaml,
    package_version,
    subprocess_runner,
)

__all__ = ["init", "sync", "slugify"]

_TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".json", ".jsonl", ".txt", ""}
_KEEP_FILE = ".gitkeep"
_NOT_CONTENT = {".DS_Store"}


def slugify(text: str) -> str:
    """A repository-friendly name.

    >>> slugify("A Field Guide to Tidal Pools!")
    'a-field-guide-to-tidal-pools'
    """
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "project"


def _target_name(rel: Path) -> Path:
    return Path(
        *(("." + part[4:]) if part.startswith("dot-") else part for part in rel.parts)
    )


def _template_files(template: Path):
    for src in sorted(template.rglob("*")):
        if src.is_file() and src.name != ".DS_Store" and "__pycache__" not in src.parts:
            yield src, _target_name(src.relative_to(template))


def _has_content(folder: Path) -> bool:
    """Whether ``folder`` exists and holds anything besides OS litter."""
    return folder.is_dir() and any(p.name not in _NOT_CONTENT for p in folder.iterdir())


def _write_once(dst: Path, text: str, project: Path, dry_run: bool) -> dict:
    rel = rel_posix(dst, project)
    if dst.exists():
        return {"file": rel, "action": "keep"}
    if not dry_run:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8")
    return {"file": rel, "action": "create"}


def init(
    path: str = ".",
    *,
    title: str | None = None,
    summary: str = "",
    create_repo: bool = False,
    owner: str | None = None,
    public: bool = False,
    dry_run: bool = False,
    template: str | None = None,
    runner: Runner = subprocess_runner,
) -> dict:
    """Scaffold a project at ``path`` (new or existing), then :func:`sync` it. Idempotent.

    ``create_repo`` also runs ``git init`` (when needed) and
    ``gh repo create [OWNER/]NAME --private --source PATH``; ``public`` makes it public,
    which a project with private spans must never be. ``dry_run`` reports what would be
    created and the commands that would run, and touches nothing.
    """
    project = Path(path).expanduser().resolve()
    title = (
        title or project.name.replace("-", " ").replace("_", " ").strip().capitalize()
    )
    values = {
        "title": title,
        "summary": summary or "(One sentence on what this work is about.)",
        "slug": slugify(project.name),
        "date": _dt.date.today().isoformat(),
        "version": package_version(),
    }
    source = Path(template) if template else data_path("template")
    actions = []
    if not dry_run:
        project.mkdir(parents=True, exist_ok=True)
    for src, rel in _template_files(source):
        dst = project / rel
        if rel.name == _KEEP_FILE and not dst.exists() and _has_content(dst.parent):
            actions.append({"file": rel.as_posix(), "action": "skip"})
            continue
        raw = src.read_text(encoding="utf-8") if src.suffix in _TEXT_SUFFIXES else None
        if raw is None:
            dst = project / rel
            existed = dst.exists()
            if not existed and not dry_run:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            actions.append(
                {"file": str(rel), "action": "keep" if existed else "create"}
            )
            continue
        text = Template(raw).safe_substitute(values) if src.suffix == ".md" else raw
        actions.append(_write_once(project / rel, text, project, dry_run))
    editions = default_editions_text()
    actions.append(_write_once(project / "editions.yaml", editions, project, dry_run))
    config = {
        "title": title,
        "summary": summary,
        "created": values["date"],
        "created_with": values["version"],
    }
    actions.append(
        _write_once(project / CONFIG_FILE, dump_yaml(config), project, dry_run)
    )
    commands = (
        _repo_commands(project, owner=owner, public=public) if create_repo else []
    )
    if dry_run:
        return {
            "ok": True,
            "project": str(project),
            "dry_run": True,
            "files": actions,
            "commands": commands,
        }
    synced = sync(project)
    ran = []
    for argv in commands:
        if argv[:2] == ["git", "init"] and (project / ".git").exists():
            continue
        done = runner(argv)
        ran.append(
            {
                "command": " ".join(argv),
                "returncode": done.returncode,
                "stderr": (done.stderr or "").strip()[-500:],
            }
        )
        if done.returncode != 0:
            break
    ok = synced["ok"] and all(r["returncode"] == 0 for r in ran)
    return {
        "ok": ok,
        "project": str(project),
        "files": actions,
        "sync": synced,
        "commands": ran,
    }


def _repo_commands(
    project: Path, *, owner: str | None, public: bool
) -> list[list[str]]:
    name = f"{owner}/{project.name}" if owner else project.name
    return [
        ["git", "init", "-q", "-b", "main", str(project)],
        [
            "gh",
            "repo",
            "create",
            name,
            "--public" if public else "--private",
            "--source",
            str(project),
        ],
    ]


def _sync_issue_forms(project: Path) -> list[dict]:
    """Write one issue form per label that has a ``form`` (tool-owned, from the label list)."""
    out = []
    target = project / ".github" / "ISSUE_TEMPLATE"
    for name, text in issue_forms(label_set(project)).items():
        dst = target / name
        if dst.exists() and dst.read_text(encoding="utf-8") == text:
            out.append({"file": rel_posix(dst, project), "action": "unchanged"})
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8")
        out.append({"file": rel_posix(dst, project), "action": "update"})
    return out


def sync(path: str = ".", *, force: bool = False) -> dict:
    """Regenerate every tool-owned file: the map region, issue forms, agents, skills, hook.

    Never touches a project-owned file (``.quiresmith.yaml`` included: the versions the
    team was rendered from are in ``team/team.yaml``).
    """
    project = Path(path).expanduser().resolve()
    files = [repomap.write_map(project)]
    files += _sync_issue_forms(project)
    rendered = team.render(project, force=force)
    return {
        "ok": rendered["ok"],
        "files": files,
        "team": rendered["rendered"],
        "findings": rendered["findings"],
    }
