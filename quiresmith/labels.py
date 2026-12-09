"""``quiresmith labels``: the kinds of work as GitHub labels, and the issue forms made from the same list.

The label list (:func:`quiresmith.settings.label_set`: the package's ``labels.yaml``
merged by name with the project's ``labels:``) is the one source of the kinds. Each
label becomes one ``gh label create NAME --force`` command, which creates it or
updates its colour and description. Labels are never deleted; labels the repository
has and the list does not know are reported. ``dry_run`` returns the commands
without running anything. :func:`issue_forms` renders a GitHub issue form for every
label that has a ``form``.
"""

from __future__ import annotations

import functools
import shlex
from pathlib import Path

from .settings import label_set
from .util import Runner, dump_yaml, subprocess_runner

__all__ = ["label_set", "label_commands", "labels", "issue_forms"]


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


def issue_forms(entries: list[dict]) -> dict[str, str]:
    """``{file name: YAML text}`` for ``.github/ISSUE_TEMPLATE/``, from the labels' ``form`` fields.

    >>> forms = issue_forms([{"name": "idea", "description": "A thought.",
    ...                       "form": [{"id": "idea", "type": "textarea", "label": "The idea", "required": True}]}])
    >>> sorted(forms)
    ['config.yml', 'idea.yml']
    >>> print(forms["idea.yml"])
    name: Idea
    description: A thought.
    labels:
    - idea
    body:
    - type: textarea
      id: idea
      attributes:
        label: The idea
      validations:
        required: true
    <BLANKLINE>
    """
    out = {"config.yml": dump_yaml({"blank_issues_enabled": True})}
    for entry in entries:
        fields = entry.get("form")
        if not fields:
            continue
        body = []
        for f in fields:
            attributes = {"label": f["label"]}
            if f.get("description"):
                attributes["description"] = f["description"]
            item = {
                "type": f.get("type", "textarea"),
                "id": f["id"],
                "attributes": attributes,
            }
            if f.get("required"):
                item["validations"] = {"required": True}
            body.append(item)
        form = {
            "name": entry["name"].replace("-", " ").capitalize(),
            "description": entry.get("description", ""),
            "labels": [entry["name"]],
            "body": body,
        }
        out[f"{entry['name']}.yml"] = dump_yaml(form)
    return out


def labels(
    path: str = ".",
    *,
    repo: str | None = None,
    dry_run: bool = False,
    runner: Runner = subprocess_runner,
) -> dict:
    """Apply the label list to the repository at ``path`` (or ``repo``, as ``owner/name``).

    Returns the commands, what each returned, and the repository's labels that the
    list does not know (``unknown``; reported, never deleted).
    """
    entries = label_set(path if Path(path).exists() else None)
    commands = label_commands(entries, repo=repo)
    if dry_run:
        return {
            "ok": True,
            "dry_run": True,
            "commands": [shlex.join(c) for c in commands],
        }
    if (
        runner is subprocess_runner
    ):  # without --repo, gh reads the repository from the folder
        runner = functools.partial(subprocess_runner, cwd=path)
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
            n.strip()
            for n in (done.stdout or "").splitlines()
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
