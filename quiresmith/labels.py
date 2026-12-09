"""``quiresmith labels``: create or update the project's labels from data, through ``gh``.

The label set is data (``data/labels.yaml``; a project may keep its own copy at
``.github/labels.yaml``). Each label becomes one ``gh label create NAME --force``
command, which creates it or updates its colour and description. Labels are never
deleted; labels the repository has and the file does not know are reported.
``dry_run`` returns the commands without running anything.
"""

from __future__ import annotations

import functools
from pathlib import Path

from .util import QuiresmithError, Runner, data_path, read_yaml, subprocess_runner

__all__ = ["label_set", "label_commands", "labels"]

PROJECT_LABELS = Path(".github") / "labels.yaml"


def label_set(project: str | Path = ".") -> list[dict]:
    """The project's labels: its own ``.github/labels.yaml`` if present, else the package's."""
    own = Path(project) / PROJECT_LABELS
    data = read_yaml(own if own.exists() else data_path("labels.yaml"), {})
    entries = data.get("labels") if isinstance(data, dict) else data
    if not isinstance(entries, list) or not all(
        isinstance(e, dict) and e.get("name") for e in entries
    ):
        raise QuiresmithError(
            "the label file must hold a `labels:` list of {name, color, description}"
        )
    return entries


def label_commands(entries: list[dict], *, repo: str | None = None) -> list[list[str]]:
    """One ``gh label create ... --force`` argument list per label.

    >>> label_commands([{"name": "idea", "color": "#fbca04", "description": "A thought."}], repo="o/r")
    [['gh', 'label', 'create', 'idea', '--color', 'fbca04', '--description', 'A thought.', '--force', '--repo', 'o/r']]
    """
    out = []
    for e in entries:
        argv = ["gh", "label", "create", str(e["name"])]
        if e.get("color"):
            argv += ["--color", str(e["color"]).lstrip("#")]
        if e.get("description"):
            argv += ["--description", str(e["description"])]
        argv.append("--force")
        if repo:
            argv += ["--repo", repo]
        out.append(argv)
    return out


def labels(
    path: str = ".",
    *,
    repo: str | None = None,
    dry_run: bool = False,
    runner: Runner = subprocess_runner,
) -> dict:
    """Apply the label set to the repository at ``path`` (or ``repo``, as ``owner/name``).

    Returns the commands, what each returned, and the repository's labels that the
    file does not know (``unknown``; reported, never deleted).
    """
    entries = label_set(path)
    commands = label_commands(entries, repo=repo)
    if (
        runner is subprocess_runner
    ):  # without --repo, gh reads the repository from the folder
        runner = functools.partial(subprocess_runner, cwd=path)
    if dry_run:
        return {
            "ok": True,
            "dry_run": True,
            "commands": [" ".join(_quote(a) for a in c) for c in commands],
        }
    results = []
    for argv in commands:
        done = runner(argv)
        results.append(
            {
                "label": argv[3],
                "returncode": done.returncode,
                "stderr": (done.stderr or "").strip(),
            }
        )
    listing = [
        "gh",
        "label",
        "list",
        "--limit",
        "500",
        "--json",
        "name",
        "--jq",
        ".[].name",
    ]
    if repo:
        listing += ["--repo", repo]
    done = runner(listing)
    known = {e["name"] for e in entries}
    unknown = (
        sorted(
            n
            for n in (done.stdout or "").split("\n")
            if n.strip() and n.strip() not in known
        )
        if done.returncode == 0
        else []
    )
    return {
        "ok": all(r["returncode"] == 0 for r in results),
        "applied": results,
        "unknown": unknown,
    }


def _quote(arg: str) -> str:
    import shlex

    return shlex.quote(arg)
