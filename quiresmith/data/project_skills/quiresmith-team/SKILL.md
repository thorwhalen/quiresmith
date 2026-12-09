---
name: quiresmith-team
description: Specialize this project's role agents (researcher, editor, verifier, figure-maker) one overlay item at a time, from checked work or the owner's corrections, and re-render them. Use on "the editor should always...", "teach the researcher to...", "stop the verifier from...", "update the agents", "distil what the agents learned", "check the team", or after the owner corrects how a role worked.
metadata:
  audience: users
---

# Specialize the team

Each role is a base shipped by quiresmith plus this project's overlay in `team/overlays/<role>.yaml`. The files in `.claude/agents/` are generated: never edit them by hand.

## Add one item

```bash
quiresmith team add editor "Spell out a unit on its first use in each chapter." \
  --reason "Two reviews in a row flagged unexplained units." --origin "issue 41"
quiresmith team add editor "Use abbreviations for units in tables only." --kind override \
  --heading "Prose" --quote "Spell out a term the first time" --reason "..." --origin "issue 44"
quiresmith team render
```

- One item at a time. Never rewrite an overlay file wholesale.
- Every item has an `origin`: the issue or correction it came from. An owner's correction becomes an item at once; a lesson an agent inferred becomes one when it recurs.
- `override` and `remove` need an anchor: a heading of the base procedure and a quote under it.
- Retire an item with `quiresmith team retire <role> <id> --reason "..."`. Every change is a line in `team/ledger.jsonl`.

## What needs the owner

A change that widens what a role can do (its tools, MCP servers, permissions, hooks, or `memory`), an item that touches verification rules, and anything sent upstream. Overlay front-matter changes of that kind are not applied until they carry `approved_by`.

## Check

`quiresmith team check` reports hand-edited generated files, broken anchors, duplicate ids and roles over the size budget. A hand edit is never overwritten without `--force`: move the change into the overlay first.
