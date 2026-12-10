"""PreToolUse guard for the verifier: allow Write and Edit only under ``claims/``.

Rendered by quiresmith into a project's ``.claude/hooks/`` and named in the
verifier agent's front matter. "Under ``claims/``" means the ``claims/`` folder
of the project, or of the same project in another git worktree of its
repository (``git worktree list``; only registered worktrees count, so a
look-alike folder does not). Claude Code passes the tool call as JSON on
stdin; exit status 2 blocks the call and shows stderr to the agent. Standard
library only, so it runs wherever the project is opened.
"""

import json
import os
import subprocess
import sys

ALLOWED = ("claims",)


def _git(directory: str, *args: str) -> str:
    """Output of ``git -C directory args``, or ``""`` when git cannot answer."""
    # no GIT_* variable may point the question at another repository
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        done = subprocess.run(
            ["git", "-C", directory, *args],
            capture_output=True,
            encoding="utf-8",
            env=env,
            timeout=10,
        )
    except (OSError, ValueError, subprocess.SubprocessError):
        return ""
    return done.stdout if done.returncode == 0 else ""


def _project_roots(project_dir: str) -> list[str]:
    """The project folder, then its twin in every other git worktree of its repository."""
    root = os.path.realpath(project_dir)
    # the project may be a folder inside its repository
    prefix = _git(root, "rev-parse", "--show-prefix").strip()
    roots = [root]
    for block in _git(root, "worktree", "list", "--porcelain").split("\n\n"):
        fields = block.split("\n")
        if any(f == "bare" or f.startswith("prunable") for f in fields):
            continue
        for field in fields:
            if field.startswith("worktree "):
                # only the worktree itself is resolved: a symlink committed at the
                # project's subfolder must not move the allowed folder elsewhere
                tree = os.path.realpath(field[len("worktree ") :])
                roots.append(os.path.normpath(os.path.join(tree, prefix)))
    return roots


def _relative(full: str, root: str) -> str:
    try:
        return os.path.relpath(full, root).replace(os.sep, "/")
    except ValueError:  # another drive (Windows): outside the project
        return full.replace(os.sep, "/")


def _allowed(rel: str) -> bool:
    return rel.split("/", 1)[0] in ALLOWED


def verdict(payload: dict, project_dir: str) -> tuple[int, str]:
    """``(exit status, message)`` for one PreToolUse payload."""
    tool_input = payload.get("tool_input") or {}
    target = tool_input.get("file_path") or tool_input.get("path") or ""
    if not target:
        return 0, ""
    root = os.path.realpath(project_dir)
    full = os.path.realpath(os.path.join(root, target))
    rel = _relative(full, root)
    # git is asked only when the project's own folder does not already allow it
    if _allowed(rel) or any(
        _allowed(_relative(full, other)) for other in _project_roots(root)[1:]
    ):
        return 0, ""
    return 2, (
        f"The verifier may write only under {', '.join(a + '/' for a in ALLOWED)}; "
        f"refused: {rel}. Report the problem in your findings instead."
    )


def main() -> int:
    """Read the hook payload from stdin and return the exit status."""
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or "."
    code, message = verdict(payload, project_dir)
    if message:
        print(message, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
