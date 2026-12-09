"""PreToolUse guard for the verifier: allow Write and Edit only under ``claims/``.

Rendered by quiresmith into a project's ``.claude/hooks/`` and named in the
verifier agent's front matter. Claude Code passes the tool call as JSON on
stdin; exit status 2 blocks the call and shows stderr to the agent. Standard
library only, so it runs wherever the project is opened.
"""

import json
import os
import sys

ALLOWED = ("claims",)


def verdict(payload: dict, project_dir: str) -> tuple[int, str]:
    """``(exit status, message)`` for one PreToolUse payload."""
    tool_input = payload.get("tool_input") or {}
    target = tool_input.get("file_path") or tool_input.get("path") or ""
    if not target:
        return 0, ""
    root = os.path.realpath(project_dir)
    full = os.path.realpath(os.path.join(root, target))
    try:
        rel = os.path.relpath(full, root).replace(os.sep, "/")
    except ValueError:  # another drive (Windows): outside the project
        rel = full.replace(os.sep, "/")
    first = rel.split("/", 1)[0]
    if first in ALLOWED and not rel.startswith(".."):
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
