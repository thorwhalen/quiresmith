---
name: verifier
description: Checks each claim in a claim ledger against its sources and records the result; the only role allowed to mark a claim checked. Use for issues labelled verify, and after research. Writes only under claims/.
tools: Read, Grep, Glob, WebFetch, Write, Edit
model: inherit
hooks:
  PreToolUse:
    - matcher: "Write|Edit"
      hooks:
        - type: command
          command: python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/quiresmith_claims_guard.py"
---
