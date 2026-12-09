"""``quiresmith map``: ``map.yaml`` is the single source; ``AGENTS.md`` shows it.

The map lists each top-level area (what it holds, the kinds of issue that touch it,
the roles that write there, its rule file). :func:`write_map` renders two tables into
``AGENTS.md`` between two markers, leaving everything outside them to the project:
"where things go" from the areas, and "who does what" from the routes carried by the
label list (:func:`quiresmith.settings.label_set`, the one list of kinds).
:func:`check_map` compares the map with the folders, the labels and the file.
"""

from __future__ import annotations

from pathlib import Path

from .settings import label_set, load_settings
from .settings import routes as label_routes
from .util import (
    QuiresmithError,
    data_path,
    finding,
    read_yaml,
    report,
    split_front_matter,
)

__all__ = [
    "BEGIN",
    "END",
    "load_map",
    "render_tables",
    "write_map",
    "check_map",
    "validate_map",
]

BEGIN = "<!-- quiresmith:map:begin -->"
END = "<!-- quiresmith:map:end -->"
_NOTICE = "<!-- Generated from map.yaml by `quiresmith map`. Edit map.yaml, not this table. -->"


def load_map(project: str | Path) -> dict:
    """The project's ``map.yaml``, validated. Raises if it is missing or malformed."""
    path = Path(project) / "map.yaml"
    if not path.exists():
        raise QuiresmithError(f"no map.yaml in {project}; run `quiresmith init` first")
    data = read_yaml(path, {})
    problems = validate_map(data)
    if problems:
        raise QuiresmithError("map.yaml: " + "; ".join(problems))
    return data


def validate_map(data: object) -> list[str]:
    """Problems with a map against ``data/map.schema.json`` (the subset it uses).

    >>> validate_map({"areas": [{"path": "notes/", "holds": "notes"}]})
    []
    >>> validate_map({"areas": [{"path": "notes", "holds": "x", "color": 1}]})
    ["area 'notes': path must end with '/'", "area 'notes': unknown key 'color'"]
    """
    import json

    schema = json.loads(data_path("map.schema.json").read_text(encoding="utf-8"))
    area_schema = schema["properties"]["areas"]["items"]
    known_area = set(area_schema["properties"])
    if not isinstance(data, dict):
        return ["the map must be a mapping with an `areas` list"]
    problems = [f"unknown key {k!r}" for k in data if k not in schema["properties"]]
    areas = data.get("areas")
    if not isinstance(areas, list):
        return problems + ["`areas` must be a list"]
    seen = set()
    for area in areas:
        if not isinstance(area, dict):
            problems.append("each area must be a mapping")
            continue
        name = area.get("path", "?")
        for key in area_schema["required"]:
            if key not in area:
                problems.append(f"area {name!r}: missing {key!r}")
        if isinstance(area.get("path"), str) and not area["path"].endswith("/"):
            problems.append(f"area {name!r}: path must end with '/'")
        for key in area:
            if key not in known_area:
                problems.append(f"area {name!r}: unknown key {key!r}")
        for key in ("kinds", "roles"):
            if key in area and not isinstance(area[key], list):
                problems.append(f"area {name!r}: {key} must be a list")
        if name in seen:
            problems.append(f"area {name!r} listed twice")
        seen.add(name)
    return problems


def _cell(value) -> str:
    if value is None or value == []:
        return ""
    if isinstance(value, list):
        return ", ".join(f"`{v}`" for v in value)
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_tables(map_data: dict, routes: dict | None = None) -> str:
    """The Markdown that goes between the markers; ``routes`` default to the package's labels.

    >>> print(render_tables({"areas": [{"path": "notes/", "holds": "Notes."}]},
    ...                     {"idea": {"to": "main"}}).splitlines()[6])
    | `notes/` | Notes. |  |  |  |
    """
    lines = [
        _NOTICE,
        "",
        "## Where things go",
        "",
        "| Area | Holds | Kinds | Roles | Rules |",
        "|---|---|---|---|---|",
    ]
    for area in map_data.get("areas", []):
        holds = _cell(area.get("holds"))
        if area.get("generated"):
            holds = f"{holds} (generated; do not edit)".strip()
        lines.append(
            f"| `{area['path']}` | {holds} | {_cell(area.get('kinds'))} | "
            f"{_cell(area.get('roles'))} | {_cell([area['rules']] if area.get('rules') else None)} |"
        )
    table = label_routes() if routes is None else routes
    route_lines = [
        "",
        "## Who does what",
        "",
        "Route an issue by its kind label. `main` is this session (the managing editor); "
        "`skill:<verb>` is the `quiresmith-<verb>` skill.",
        "",
        "| Kind | Handled by | Then |",
        "|---|---|---|",
    ]
    for kind, route in table.items():
        route_lines.append(
            f"| `{kind}` | {route.get('to', '')} | {route.get('then', '')} |"
        )
    return "\n".join(lines + route_lines)


def _replace_region(text: str, region: str) -> str:
    block = f"{BEGIN}\n{region}\n{END}"
    if BEGIN in text and END in text:
        start = text.index(BEGIN)
        end = text.index(END, start) + len(END)
        return text[:start] + block + text[end:]
    if BEGIN in text or END in text:
        raise QuiresmithError(
            "AGENTS.md has only one of the two map markers; fix it by hand"
        )
    sep = (
        ""
        if text.endswith("\n\n") or not text
        else ("\n" if text.endswith("\n") else "\n\n")
    )
    return text + sep + block + "\n"


def write_map(project: str | Path = ".", *, target: str = "AGENTS.md") -> dict:
    """Regenerate the map region of ``target``. Idempotent; text outside the markers is kept."""
    project = Path(project)
    map_data = load_map(project)
    path = project / target
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    new = _replace_region(old, render_tables(map_data, label_routes(project)))
    changed = new != old
    if changed:
        path.write_text(new, encoding="utf-8")
    return {"file": target, "action": "update" if changed else "unchanged"}


def _rule_paths(rule_file: Path) -> list[str]:
    meta, _ = split_front_matter(rule_file.read_text(encoding="utf-8"))
    paths = meta.get("paths") or []
    return [paths] if isinstance(paths, str) else list(paths)


def check_map(
    project: str | Path = ".",
    *,
    target: str = "AGENTS.md",
    settings: dict | None = None,
) -> dict:
    """Compare the map with the folders and with ``target``; return a report.

    Errors: a top-level folder with no entry, an entry whose folder is missing (unless
    ``generated``), a kind that is not a label, a table that differs from what the map
    generates. Warnings: a root
    file over the line limit, a ``CLAUDE.md`` that does not import ``AGENTS.md``, a rule
    file whose ``paths`` do not cover its area.
    """
    project = Path(project)
    limits = (settings or load_settings(project)).get("map", {})
    findings: list[dict] = []
    try:
        map_data = load_map(project)
    except QuiresmithError as e:
        return report([finding("error", "map-invalid", str(e), file="map.yaml")])
    listed = {a["path"].rstrip("/") for a in map_data["areas"]}
    kinds = {e["name"] for e in label_set(project)}
    for area in map_data["areas"]:
        for kind in area.get("kinds") or []:
            if kind not in kinds:
                findings.append(
                    finding(
                        "error",
                        "map-kind",
                        f"area {area['path']}: kind {kind!r} is not a label",
                        file="map.yaml",
                    )
                )
    ignored = set(limits.get("ignore_top_level", []))
    for child in sorted(project.iterdir()):
        if (
            child.is_dir()
            and not child.name.startswith(".")
            and child.name not in ignored
        ):
            if child.name not in listed:
                findings.append(
                    finding(
                        "error",
                        "map-unlisted",
                        f"top-level folder {child.name}/ has no entry in map.yaml",
                        file="map.yaml",
                    )
                )
    for area in map_data["areas"]:
        folder = project / area["path"]
        if not folder.is_dir() and not area.get("generated"):
            findings.append(
                finding(
                    "error",
                    "map-missing",
                    f"{area['path']} is in map.yaml but does not exist",
                    file="map.yaml",
                )
            )
        rules = area.get("rules")
        if rules:
            rule_file = project / rules
            if not rule_file.exists():
                findings.append(
                    finding(
                        "warning",
                        "rule-missing",
                        f"rule file {rules} does not exist",
                        file="map.yaml",
                    )
                )
            else:
                covered = [
                    p for p in _rule_paths(rule_file) if p.startswith(area["path"])
                ]
                if not covered:
                    findings.append(
                        finding(
                            "warning",
                            "rule-paths",
                            f"{rules} has no `paths:` entry under {area['path']}",
                            file=rules,
                        )
                    )
    path = project / target
    if not path.exists():
        findings.append(
            finding(
                "error",
                "map-stale",
                f"{target} does not exist; run `quiresmith map`",
                file=target,
            )
        )
    else:
        text = path.read_text(encoding="utf-8")
        if (
            _replace_region(text, render_tables(map_data, label_routes(project)))
            != text
        ):
            findings.append(
                finding(
                    "error",
                    "map-stale",
                    f"the table in {target} differs from map.yaml; run `quiresmith map`",
                    file=target,
                )
            )
    max_lines = limits.get("root_file_max_lines", 200)
    for name in ("AGENTS.md", "CLAUDE.md"):
        root_file = project / name
        if root_file.exists():
            n = len(root_file.read_text(encoding="utf-8").splitlines())
            if n > max_lines:
                findings.append(
                    finding(
                        "warning",
                        "root-too-long",
                        f"{name} has {n} lines (limit {max_lines})",
                        file=name,
                    )
                )
    claude = project / "CLAUDE.md"
    if claude.exists() and "@AGENTS.md" not in claude.read_text(encoding="utf-8"):
        findings.append(
            finding(
                "warning",
                "claude-import",
                "CLAUDE.md does not import @AGENTS.md",
                file="CLAUDE.md",
            )
        )
    return report(findings)
