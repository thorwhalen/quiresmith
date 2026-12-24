"""``quiresmith claims check``: the claim ledger's data rules and its change rule (ADR 0004).

A ledger is one JSON Lines file per output file, ``claims/<file-stem>.jsonl``, one row
per factual claim as used there::

    {"id": "c-0001", "text": "...", "where": {"file": "chapters/01-x.md",
     "quote": {"exact": "...", "prefix": "...", "suffix": "..."}},
     "sources": [{"key": "doe2020", "locator": "p. 4", "quote": {"exact": "..."}}],
     "status": "unchecked", "written_by": "main", "checked_by": null,
     "checked_at": null, "note": ""}

Data rules (:func:`check`): whoever drafts writes ``unchecked`` rows only; any other
status needs ``checked_by`` equal to the verifier's name and different from
``written_by``, and a ``checked_at`` date; ``supported`` needs a stored source quote,
found in the source's cached text when ``sources/text/<key>.txt`` exists; source keys
must be in ``sources/sources.json``; the claim's own quote must still be in its file.

Change rule (:func:`check_commit`): a commit that moves any row to a checked status
must be the verifier's (its message carries the verifier trailer), and a verifier
commit may touch only ``claims/``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .settings import load_settings
from .util import (
    rel_posix,
    QuiresmithError,
    Runner,
    finding,
    read_jsonl,
    report,
    subprocess_runner,
)

__all__ = ["STATUSES", "CHECKED", "check", "check_rows", "check_commit"]

STATUSES = (
    "unchecked",
    "supported",
    "unsupported",
    "unverifiable",
    "contested",
    "retired",
)
#: Statuses only the verifier may set.
CHECKED = ("supported", "unsupported", "unverifiable", "contested")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")


def _settings(settings: dict | None, project: str | Path | None = None) -> dict:
    return (settings or load_settings(project)).get("claims", {})


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _source_keys(project: Path) -> set[str] | None:
    path = project / "sources" / "sources.json"
    if not path.exists():
        return None
    try:
        items = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return None
    return {i.get("id") for i in items if isinstance(i, dict)}


def _cached_text(project: Path, key: str) -> str | None:
    for suffix in (".txt", ".md"):
        path = project / "sources" / "text" / f"{key}{suffix}"
        if path.exists():
            return _norm(path.read_text(encoding="utf-8"))
    return None


def check_rows(
    rows: list[tuple[int, object]],
    *,
    ledger: str,
    project: str | Path = ".",
    settings: dict | None = None,
) -> list[dict]:
    """Findings for ``(line, row)`` pairs from one ledger file."""
    project = Path(project)
    verifier = _settings(settings, project).get("verifier", "verifier")
    keys = _source_keys(project)
    out: list[dict] = []
    seen: dict[str, int] = {}
    for line, row in rows:
        at = {"file": ledger, "line": line}
        if isinstance(row, Exception) or not isinstance(row, dict):
            out.append(finding("error", "row-json", f"not a JSON object: {row}", **at))
            continue
        cid = row.get("id")
        at["id"] = cid
        for key in ("id", "text", "status", "written_by"):
            if not row.get(key):
                out.append(finding("error", "row-field", f"missing {key!r}", **at))
        if cid in seen:
            out.append(
                finding(
                    "error", "row-duplicate", f"id {cid} also on line {seen[cid]}", **at
                )
            )
        seen[cid] = line
        status = row.get("status")
        if status not in STATUSES:
            out.append(
                finding(
                    "error",
                    "row-status",
                    f"status {status!r} is not one of {STATUSES}",
                    **at,
                )
            )
            continue
        checked_by = row.get("checked_by")
        if status in CHECKED:
            if checked_by != verifier:
                out.append(
                    finding(
                        "error",
                        "only-verifier",
                        f"status {status!r} may be set only by {verifier!r}, not {checked_by!r}",
                        **at,
                    )
                )
            if checked_by and checked_by == row.get("written_by"):
                out.append(
                    finding(
                        "error",
                        "self-check",
                        f"{checked_by!r} both wrote and checked this claim",
                        **at,
                    )
                )
            if not _DATE.match(str(row.get("checked_at") or "")):
                out.append(
                    finding(
                        "error",
                        "checked-at",
                        "a checked row needs checked_at (YYYY-MM-DD)",
                        **at,
                    )
                )
        elif status == "unchecked" and checked_by:
            out.append(
                finding(
                    "warning",
                    "unchecked-with-checker",
                    "an unchecked row names a checker",
                    **at,
                )
            )
        sources = row.get("sources") or []
        quoted = [
            s
            for s in sources
            if isinstance(s, dict) and (s.get("quote") or {}).get("exact")
        ]
        if status == "supported" and not quoted:
            out.append(
                finding(
                    "error",
                    "supported-no-quote",
                    "a supported row needs at least one source quote",
                    **at,
                )
            )
        for src in sources:
            key = src.get("key") if isinstance(src, dict) else None
            if not key:
                out.append(
                    finding("error", "source-key", "a source entry has no key", **at)
                )
                continue
            if keys is not None and key not in keys:
                out.append(
                    finding(
                        "error",
                        "source-unknown",
                        f"source key {key!r} is not in sources/sources.json",
                        **at,
                    )
                )
            exact = (src.get("quote") or {}).get("exact")
            cached = _cached_text(project, key) if exact else None
            if exact and cached is not None and _norm(exact) not in cached:
                out.append(
                    finding(
                        "error",
                        "quote-drift",
                        f"the quote from {key!r} is not in its cached text",
                        **at,
                    )
                )
        where = row.get("where") or {}
        target = where.get("file")
        if not target:
            out.append(finding("error", "row-where", "missing where.file", **at))
        elif status != "retired":
            path = project / target
            if not path.exists():
                out.append(
                    finding("error", "where-missing", f"{target} does not exist", **at)
                )
            else:
                exact = (where.get("quote") or {}).get("exact")
                if exact and _norm(exact) not in _norm(
                    path.read_text(encoding="utf-8")
                ):
                    out.append(
                        finding(
                            "warning",
                            "sentence-gone",
                            f"the claim's quote is no longer in {target}; retire or re-anchor it",
                            **at,
                        )
                    )
    return out


def check(path: str = ".", *, settings: dict | None = None) -> dict:
    """Check every ledger under ``claims/``; return a report with counts by status."""
    project = Path(path)
    findings: list[dict] = []
    counts = dict.fromkeys(STATUSES, 0)
    for ledger in sorted((project / "claims").glob("*.jsonl")):
        rows = read_jsonl(ledger)
        rel = rel_posix(ledger, project)
        findings += check_rows(rows, ledger=rel, project=project, settings=settings)
        for _, row in rows:
            if isinstance(row, dict) and row.get("status") in counts:
                counts[row["status"]] += 1
    return report(findings, counts=counts)


def _rows_by_id(text: str) -> dict[str, dict]:
    out = {}
    for line in text.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and row.get("id"):
            out[row["id"]] = row
    return out


def check_commit(
    path: str = ".",
    *,
    rev: str = "HEAD",
    settings: dict | None = None,
    runner: Runner = subprocess_runner,
) -> dict:
    """Check one commit against the change rule. Needs ``git``.

    Errors: a commit without the verifier trailer that moves a row to a checked status
    (or changes a checked row), and a commit with the trailer that touches anything
    outside ``claims/``.
    """
    trailer = _settings(settings, path).get("verifier_trailer", "Checked-by: verifier")
    git = ["git", "-C", str(path)]

    def run(*args: str) -> str:
        done = runner([*git, *args])
        if done.returncode != 0:
            raise QuiresmithError(
                f"git {' '.join(args)} failed: {(done.stderr or '').strip()}"
            )
        return done.stdout or ""

    message = run("log", "-1", "--format=%B", rev)
    is_verifier = trailer.casefold() in message.casefold()
    # paths as seen from the project, which may be a folder inside its repository
    prefix = run("rev-parse", "--show-prefix").strip()
    # -z: otherwise git quotes a non-ASCII path, which then matches nothing
    listing = run(
        "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", "-z", rev
    )
    names = [f for f in listing.split("\0") if f]
    inside = [f[len(prefix) :] for f in names if f.startswith(prefix)]
    outside = [f for f in names if not f.startswith(prefix)]  # repository-relative
    if not (Path(path) / "claims").is_dir() and not any(
        f.startswith("claims/") for f in inside
    ):
        raise QuiresmithError(
            f"{path} holds no quiresmith project (no claims/ folder): "
            "give the project's folder, which may be inside the repository"
        )
    changed = inside + outside
    findings: list[dict] = []
    if is_verifier:
        for f in outside + [f for f in inside if not f.startswith("claims/")]:
            findings.append(
                finding(
                    "error",
                    "verifier-outside-claims",
                    f"a verifier commit touches {f}",
                    file=f,
                    rev=rev,
                )
            )
        return report(findings, rev=rev, verifier=True, files=changed)
    has_parent = (
        runner([*git, "rev-parse", "--verify", "--quiet", f"{rev}^"]).returncode == 0
    )
    for f in inside:
        if not (f.startswith("claims/") and f.endswith(".jsonl")):
            continue
        after_done = runner([*git, "show", f"{rev}:./{f}"])
        after = (
            _rows_by_id(after_done.stdout or "") if after_done.returncode == 0 else {}
        )
        before_done = runner([*git, "show", f"{rev}^:./{f}"]) if has_parent else None
        before = (
            _rows_by_id(before_done.stdout or "")
            if before_done is not None and before_done.returncode == 0
            else {}
        )
        for cid, row in after.items():
            old = before.get(cid, {})
            moved = row.get("status") in CHECKED and (
                old.get("status") != row.get("status")
                or old.get("sources") != row.get("sources")
                or old.get("checked_by") != row.get("checked_by")
            )
            if moved:
                findings.append(
                    finding(
                        "error",
                        "checked-outside-verifier",
                        f"claim {cid} was set to {row.get('status')!r} in a commit without {trailer!r}",
                        file=f,
                        id=cid,
                        rev=rev,
                    )
                )
    return report(findings, rev=rev, verifier=False, files=changed)
