# quiresmith.team

`quiresmith team`: render role agents and project skills from a base plus an overlay.

ADR 0001 in code. Each role has a **base** in the package (`data/roles/<role>/agent.md`
for front-matter defaults, `core.md` for the procedure) and, in the project, an
itemized **overlay** (`team/overlays/<role>.yaml`). [`render()`](#quiresmith.team.render) writes base plus
overlay into `.claude/agents/<role>.md`, and the project skills into
`.claude/skills/quiresmith-<verb>/SKILL.md`. Every generated file carries one
`GENERATED` line holding the SHA-256 of the rest of the file, so a hand edit is
detected, reported, and never overwritten without `force`. Every change appends one
line to `team/ledger.jsonl`.

Overlay items are `add` (appended under “Project additions”), `override` (replace
an anchored passage) or `remove` (delete it). An anchor is a heading of the base
procedure and a quote under it. Front-matter changes that widen what a role can do
are applied only when they carry `approved_by`.

### Functions

| [`project_skills`](#quiresmith.team.project_skills)([skills_dir])                      | The skills rendered into every project: the folders of `data/project_skills/`.         |
|----------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| [`upgrade`](#quiresmith.team.upgrade)([project])                                | Render every role and skill from the installed base and move their pinned versions.    |
| [`base_roles`](#quiresmith.team.base_roles)([roles_dir])                           | Names of the roles the package ships (or that `roles_dir` holds).                      |
| [`render_role`](#quiresmith.team.render_role)(role[, overlay, roles_dir, limits])   | The text of `.claude/agents/<role>.md` for a base and an (optional) overlay.           |
| [`file_status`](#quiresmith.team.file_status)(path)                                 | `missing`, `generated` (hash matches), `hand-edited` or `foreign` (no stamp).          |
| [`lint_overlay`](#quiresmith.team.lint_overlay)(overlay, base_meta, base_body, \*)   | Findings for one overlay against its base: schema, ids, anchors, budget, widening.     |
| [`render`](#quiresmith.team.render)([project, roles, force, upgrade, by, ...]) | Render every role agent and project skill into `project/.claude/`.                     |
| [`check`](#quiresmith.team.check)([project, settings, roles_dir, skills_dir]) | Check the team without writing: overlays, hand edits, roles behind the installed base. |
| [`add`](#quiresmith.team.add)(role[, text, project, kind, heading, ...])    | Add ONE item to a role's overlay and record it in the ledger.                          |
| [`retire`](#quiresmith.team.retire)(role, item_id, \*[, project, reason, by])  | Retire one overlay item (it stays in the file, with `status: retired`).                |

### quiresmith.team.add(role, text='', `*`, project='.', kind='add', heading=None, quote=None, reason='', origin='', cls='instance', item_id=None, by='team-skill', roles_dir=None)

Add ONE item to a role’s overlay and record it in the ledger. Does not render.

Refuses an item the overlay lint would reject (no reason or origin, an anchor that
does not resolve against the base), so a bad item never reaches the file.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.team.base_roles(roles_dir=None)

Names of the roles the package ships (or that `roles_dir` holds).

```pycon
>>> base_roles()
['editor', 'figure-maker', 'researcher', 'verifier']
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### quiresmith.team.check(project='.', `*`, settings=None, roles_dir=None, skills_dir=None)

Check the team without writing: overlays, hand edits, roles behind the installed base.

`roles_dir` and `skills_dir` are test hooks, not seams.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.team.file_status(path)

`missing`, `generated` (hash matches), `hand-edited` or `foreign` (no stamp).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.team.lint_overlay(overlay, base_meta, base_body, `*`, role=None, limits=None)

Findings for one overlay against its base: schema, ids, anchors, budget, widening.

`limits` is the `team` section of the settings (default: the package’s).

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)]

### quiresmith.team.project_skills(skills_dir=None)

The skills rendered into every project: the folders of `data/project_skills/`.

```pycon
>>> project_skills()
['quiresmith-capture', 'quiresmith-publish', 'quiresmith-team', 'quiresmith-work']
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### quiresmith.team.render(project='.', `*`, roles=None, force=False, upgrade=False, by='quiresmith', settings=None, roles_dir=None, skills_dir=None)

Render every role agent and project skill into `project/.claude/`. Idempotent.

A role is rendered from the base version recorded for it in `team/team.yaml`.
When the installed quiresmith differs, the role keeps its file and is reported
`behind`; only `upgrade` (the `team upgrade` verb) renders it from the
installed base and moves its `base_version`. A role whose overlay has an error (a
broken anchor, a duplicate id) is `held` on its current file; the other roles go
on. A role in `fork` mode is the project’s own and is never rendered. Rendering
twice changes nothing, the ledger included.

`roles_dir` and `skills_dir` are test hooks (fixture bases), not seams.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.team.render_role(role, overlay=None, `*`, roles_dir=None, limits=None)

The text of `.claude/agents/<role>.md` for a base and an (optional) overlay.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.team.retire(role, item_id, `*`, project='.', reason='', by='team-skill')

Retire one overlay item (it stays in the file, with `status: retired`).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.team.upgrade(project='.', \*\*kwargs)

Render every role and skill from the installed base and move their pinned versions.

Each moved role gets an `upgrade` ledger line naming both versions. A role with a
broken anchor is held on its old file and old version; the others still move.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)
