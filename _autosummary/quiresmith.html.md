# quiresmith

quiresmith: agent primitives that set up and run research-to-publication projects in a GitHub repository.

A person says “I want to write X”; quiresmith lays out a repository for it (chapters,
notes, sources, claim ledgers, figures), gives it labels and a map agents can trust,
and renders a team of role agents (researcher, editor, verifier, figure maker) and
skills into the project’s own `.claude/` folder. The book kit `bindmark` builds
the editions.

```pycon
>>> import quiresmith
>>> sorted(quiresmith.base_roles())
['editor', 'figure-maker', 'researcher', 'verifier']
```

The functions below are the whole public surface; each takes a project path and
returns plain data. The command line exposes the same verbs (`quiresmith --help`).

### Functions

| [`base_roles`](#quiresmith.base_roles)([roles_dir])                         | Names of the roles the package ships (or that `roles_dir` holds).                                                |
|--------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|
| [`build`](#quiresmith.build)([path, edition, cut, out, render])        | Build `edition` (`human`, `agent`, or both when omitted) in `cut` (`full` or `public`).                          |
| [`check`](#quiresmith.check)(\*[, which, runner, find_module])         | Check the programs and packages quiresmith needs; say how to fix what is missing.                                |
| [`check_claims`](#quiresmith.check_claims)([path, settings])                  | Check every ledger under `claims/`; return a report with counts by status.                                       |
| [`check_commit`](#quiresmith.check_commit)([path, rev, settings, runner])     | Check one commit against the change rule.                                                                        |
| [`check_map`](#quiresmith.check_map)([project, target, settings])          | Compare the map with the folders and with `target`; return a report.                                             |
| [`file_status`](#quiresmith.file_status)(path)                               | `missing`, `generated` (hash matches), `hand-edited` or `foreign` (no stamp).                                    |
| [`init`](#quiresmith.init)([path, title, summary, create_repo, ...])  | Scaffold a project at `path` (new or existing), then [`sync()`](#quiresmith.sync) it. |
| [`install_skills`](#quiresmith.install_skills)(\*[, home, force, dry_run, ...]) | Copy the user-level skills into `home` (default: every Claude home on this machine).                             |
| [`label_commands`](#quiresmith.label_commands)(entries, \*[, repo])             | One <br/><br/>```<br/>``<br/>```<br/><br/>gh label create .                                                      |
| [`label_set`](#quiresmith.label_set)([project])                            | The kinds of work: the package's labels merged by name with the project's `labels:`.                             |
| [`labels`](#quiresmith.labels)([path, repo, dry_run, runner])           | Apply the label list to the repository at `path` (or `repo`, as `owner/name`).                                   |
| [`load_settings`](#quiresmith.load_settings)([project])                        | The check settings: `data/checks.yaml` with the project's `checks:` over it.                                     |
| [`lint`](#quiresmith.lint)([path, settings, render])                  | Run every check on the project at `path` and return one report.                                                  |
| [`render_role`](#quiresmith.render_role)(role[, overlay, roles_dir, limits]) | The text of `.claude/agents/<role>.md` for a base and an (optional) overlay.                                     |
| [`sync`](#quiresmith.sync)([path, force])                             | Regenerate every tool-owned file: the map region, issue forms, agents, skills, hook.                             |
| [`team_add`](#quiresmith.team_add)(role[, text, project, kind, ...])      | Add ONE item to a role's overlay and record it in the ledger.                                                    |
| [`team_check`](#quiresmith.team_check)([project, settings, roles_dir, ...]) | Check the team without writing: overlays, hand edits, roles behind the installed base.                           |
| [`team_render`](#quiresmith.team_render)([project, roles, force, ...])       | Render every role agent and project skill into `project/.claude/`.                                               |
| [`team_retire`](#quiresmith.team_retire)(role, item_id, \*[, project, ...])  | Retire one overlay item (it stays in the file, with `status: retired`).                                          |
| [`team_upgrade`](#quiresmith.team_upgrade)([project])                         | Render every role and skill from the installed base and move their pinned versions.                              |
| [`write_map`](#quiresmith.write_map)([project, target])                    | Regenerate the map region of `target`.                                                                           |

### Exceptions

| [`QuiresmithError`](#quiresmith.QuiresmithError)   | An expected failure: what was asked cannot be done.   |
|--------------------------------------------------------------------|-------------------------------------------------------|

### *exception* quiresmith.QuiresmithError

Bases: [`Exception`](https://docs.python.org/3/builtins/exceptions.html#Exception)

An expected failure: what was asked cannot be done. Shown as one line.

### quiresmith.base_roles(roles_dir=None)

Names of the roles the package ships (or that `roles_dir` holds).

```pycon
>>> base_roles()
['editor', 'figure-maker', 'researcher', 'verifier']
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### quiresmith.build(path='.', \*, edition=None, cut='full', out=None, render=<module 'bindmark' from '/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/bindmark/_\_init_\_.py'>)

Build `edition` (`human`, `agent`, or both when omitted) in `cut` (`full` or `public`).

Writes `build/<cut>/human/` and `build/<cut>/agent/` (bindmark’s layout) unless
`out` names another folder.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.check(\*, which=<function which>, runner=<function subprocess_runner>, find_module=<function find_spec>)

Check the programs and packages quiresmith needs; say how to fix what is missing.

Returns `{"ok": bool, "checks": [{name, level, ok, detail, why, fix}]}`.
`ok` is false only when a `required` entry fails. `runner` is the seam for
external programs; `which` and `find_module` are test hooks.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.check_claims(path='.', `*`, settings=None)

Check every ledger under `claims/`; return a report with counts by status.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.check_commit(path='.', \*, rev='HEAD', settings=None, runner=<function subprocess_runner>)

Check one commit against the change rule. Needs `git`.

Errors: a commit without the verifier trailer that moves a row to a checked status
(or changes a checked row), and a commit with the trailer that touches anything
outside `claims/`.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.check_map(project='.', `*`, target='AGENTS.md', settings=None)

Compare the map with the folders and with `target`; return a report.

Errors: a top-level folder with no entry, an entry whose folder is missing (unless
`generated`), a kind that is not a label, a table that differs from what the map
generates. Warnings: a root
file over the line limit, a `CLAUDE.md` that does not import `AGENTS.md`, a rule
file whose `paths` do not cover its area.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.file_status(path)

`missing`, `generated` (hash matches), `hand-edited` or `foreign` (no stamp).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.init(path='.', \*, title=None, summary='', create_repo=False, owner=None, public=False, dry_run=False, template=None, runner=<function subprocess_runner>)

Scaffold a project at `path` (new or existing), then [`sync()`](#quiresmith.sync) it. Idempotent.

`create_repo` also runs `git init` (when needed) and
`gh repo create [OWNER/]NAME --private --source PATH`; `public` makes it public,
which a project with private spans must never be. `dry_run` reports what would be
created and the commands that would run, and touches nothing.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.install_skills(\*, home=None, force=False, dry_run=False, install=<function install_bundled>)

Copy the user-level skills into `home` (default: every Claude home on this machine).

Idempotent: `ok` when already current. Returns one row per (home, skill).

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)]

### quiresmith.label_commands(entries, `*`, repo=None)

One `gh label create ... --force` argument list per label.

```pycon
>>> label_commands([{"name": "idea", "color": "#fbca04", "description": "A thought."}], repo="o/r")
[['gh', 'label', 'create', 'idea', '--color', 'fbca04', '--description', 'A thought.', '--force', '--repo', 'o/r']]
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]]

### quiresmith.label_set(project=None)

The kinds of work: the package’s labels merged by name with the project’s `labels:`.

```pycon
>>> [e["name"] for e in label_set()][:3]
['idea', 'research', 'verify']
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)]

### quiresmith.labels(path='.', \*, repo=None, dry_run=False, runner=<function subprocess_runner>)

Apply the label list to the repository at `path` (or `repo`, as `owner/name`).

Returns the commands, what each returned, and the repository’s labels that the
list does not know (`unknown`; reported, never deleted).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.lint(path='.', \*, settings=None, render=<module 'bindmark' from '/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/bindmark/_\_init_\_.py'>)

Run every check on the project at `path` and return one report.

`render` is the book kit (default bindmark); its `lint` gets the settings’
`figures:` section as `thresholds` and the project’s `theme:`. The report
holds the findings and, under `chapters`, the kit’s statistics for each chapter
in reading order (`{"file", "stats"}`).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.load_settings(project=None)

The check settings: `data/checks.yaml` with the project’s `checks:` over it.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.render_role(role, overlay=None, `*`, roles_dir=None, limits=None)

The text of `.claude/agents/<role>.md` for a base and an (optional) overlay.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.sync(path='.', `*`, force=False)

Regenerate every tool-owned file: the map region, issue forms, agents, skills, hook.

Never touches a project-owned file (`.quiresmith.yaml` included: the versions the
team was rendered from are in `team/team.yaml`), and keeps an issue form, agent,
skill or hook file that quiresmith did not write or that was edited since, unless
`force` (which replaces all of them).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.team_add(role, text='', `*`, project='.', kind='add', heading=None, quote=None, reason='', origin='', cls='instance', item_id=None, by='team-skill', roles_dir=None)

Add ONE item to a role’s overlay and record it in the ledger. Does not render.

Refuses an item the overlay lint would reject (no reason or origin, an anchor that
does not resolve against the base), so a bad item never reaches the file.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.team_check(project='.', `*`, settings=None, roles_dir=None, skills_dir=None)

Check the team without writing: overlays, hand edits, roles behind the installed base.

`roles_dir` and `skills_dir` are test hooks, not seams.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.team_render(project='.', `*`, roles=None, force=False, upgrade=False, by='quiresmith', settings=None, roles_dir=None, skills_dir=None)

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

### quiresmith.team_retire(role, item_id, `*`, project='.', reason='', by='team-skill')

Retire one overlay item (it stays in the file, with `status: retired`).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.team_upgrade(project='.', \*\*kwargs)

Render every role and skill from the installed base and move their pinned versions.

Each moved role gets an `upgrade` ledger line naming both versions. A role with a
broken anchor is held on its old file and old version; the others still move.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.write_map(project='.', `*`, target='AGENTS.md')

Regenerate the map region of `target`. Idempotent; text outside the markers is kept.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### Modules

| [`claims`](quiresmith.claims.html.md#module-quiresmith.claims)     | `quiresmith claims check`: the claim ledger's data rules and its change rule (ADR 0004).                   |
|--------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------|
| [`install`](quiresmith.install.html.md#module-quiresmith.install)   | `quiresmith install-skills`: put the bootstrap skill where Claude Code finds it before any project exists. |
| [`kit`](quiresmith.kit.html.md#module-quiresmith.kit)           | The one place quiresmith talks to the book kit, `bindmark`.                                                |
| [`repomap`](quiresmith.repomap.html.md#module-quiresmith.repomap)   | `quiresmith map`: `map.yaml` is the single source; `AGENTS.md` shows it.                                   |
| [`scaffold`](quiresmith.scaffold.html.md#module-quiresmith.scaffold) | `quiresmith init` and `quiresmith sync`: lay out a project, then keep its tool-owned files current.        |
| [`settings`](quiresmith.settings.html.md#module-quiresmith.settings) | One loader for a project's settings: the package's defaults with the project's overrides laid over them.   |
| [`team`](quiresmith.team.html.md#module-quiresmith.team)         | `quiresmith team`: render role agents and project skills from a base plus an overlay.                      |
| [`tools`](quiresmith.tools.html.md#module-quiresmith.tools)       | The verbs quiresmith offers, as plain functions: the single list every surface is made from.               |
| [`util`](quiresmith.util.html.md#module-quiresmith.util)         | Shared helpers: package data, YAML and front matter, file writes, and the runner seam.                     |
