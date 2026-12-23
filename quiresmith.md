> built 2026-12-23 14:52 UTC from 47e5079 (main) · quiresmith 0.0.5. Details: build_info.json

# index.html.md

# quiresmith

Set up and run a research-to-publication project (a book, a long report, a series of articles) as a GitHub repository worked by AI agents.

```bash
pip install quiresmith
quiresmith install-skills                 # the bootstrap skill, at user level
quiresmith init tidal-pools --title "A Field Guide to Tidal Pools"
quiresmith labels tidal-pools --dry-run   # then without --dry-run
```

You get a repository laid out for the work (`chapters/ notes/ sources/ claims/ figures/ research/ team/`), a label per kind of work, an `AGENTS.md` map agents can trust, and a team of role agents and skills rendered into the project’s own `.claude/` folder, so every collaborator and every session that opens the repository has them.

Or just tell Claude Code “I want to write a book about tide pools”: the `quiresmith-setup` skill runs the commands above.

## What is in a project

| Piece                         | What it is                                                                                                                               | Who writes it                                               |
|-------------------------------|------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------|
| `map.yaml`                    | What each folder holds, which kinds of issue touch it, which roles write there                                                           | The project                                                 |
| `AGENTS.md`                   | The entry point for agents; its map tables are generated from `map.yaml`                                                                 | The project, except between the markers                     |
| Labels                        | `idea research verify structure draft figure publish tooling needs-human blocked`: the kind of work. Progress is the native issue status | Data, applied with `gh`                                     |
| `.claude/agents/`             | `researcher`, `editor`, `verifier`, `figure-maker`, rendered from a base plus the project’s overlay                                      | `quiresmith team render` only                               |
| `.claude/skills/quiresmith-*` | `capture`, `work`, `publish`, `team`                                                                                                     | `quiresmith team render` only                               |
| `team/overlays/<role>.yaml`   | The project’s itemized changes to a role, each with a reason and an origin                                                               | The project, one item at a time                             |
| `team/ledger.jsonl`           | Append-only record of every change to the team                                                                                           | quiresmith                                                  |
| `claims/<file>.jsonl`         | One row per factual claim, with quote selectors into the text and its sources                                                            | Writers add `unchecked` rows; only the verifier checks them |
| `editions.yaml`               | What the human and agent editions do with `detail`, `agent-only`, `human-only` blocks                                                    | The project                                                 |

## Commands

| Command                                                           | Does                                                                                                                                                                                                                                   |
|-------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `quiresmith check`                                                | Is this machine ready? Each missing piece comes with its install command                                                                                                                                                               |
| `quiresmith init [PATH]`                                          | Lay out a new project, or adopt an existing folder: never moves or overwrites a file. `--create-repo` also runs `gh repo create --private`                                                                                             |
| `quiresmith sync [PATH]`                                          | Regenerate every tool-owned file (map tables, issue forms, agents, skills, the verifier’s guard); an issue form, agent, skill or hook file it did not write, or one edited since, is kept and reported (`--force` replaces them all)   |
| `quiresmith labels [PATH]`                                        | Create or update the labels (`gh label create --force`); `--dry-run` prints the commands                                                                                                                                               |
| `quiresmith map [PATH]`                                           | Write the map tables into `AGENTS.md`; `--check` compares map, folders and file                                                                                                                                                        |
| `quiresmith team render` / `upgrade` / `check` / `add` / `retire` | Render the team (a role pinned to an older version is reported `behind` and kept); move it to the installed base; report hand edits and broken anchors; add or retire one overlay item                                                 |
| `quiresmith claims check`                                         | The claim ledger’s rules; `--commit REV` checks a commit against the change rule                                                                                                                                                       |
| `quiresmith lint`                                                 | Chapter order, notes (ids, links, orphans, citations; code is skipped), claims, and editions, figures and in-page anchors through the book kit, with its statistics per chapter (visible words, figures, longest run without a visual) |
| `quiresmith build`                                                | `--edition human|agent`, `--cut full|public`, rendered by the book kit [bindmark](https://github.com/thorwhalen/bindmark)                                                                                                              |
| `quiresmith install-skills`                                       | Put the `quiresmith-setup` skill in your Claude Code home                                                                                                                                                                              |

Every command prints JSON and exits non-zero when its report is not ok.

## Specializing the agents

Each role ships as a base (front matter and a procedure). A project specializes it with items in `team/overlays/<role>.yaml`: `add` a line, `override` or `remove` an anchored passage. `quiresmith team render` writes base plus overlay into `.claude/agents/<role>.md` with a hash line, so a hand edit is detected and never overwritten without `--force`. Changes that widen what a role can do (tools, MCP servers, permissions, hooks, memory) are applied only when they carry `approved_by`.

```bash
quiresmith team add editor "Spell out a unit on its first use in each chapter." \
  --reason "two reviews flagged unexplained units" --origin "issue 41"
quiresmith team render
```

## The verifier

Only the verifier may mark a claim checked, and it may not check a claim it wrote. Three layers keep it honest: the ledger’s data rules (`claims check`), a change rule on commits (a commit that marks claims checked must carry `Checked-by: verifier` and may touch only `claims/`; the verifier has no shell, so the session that called it makes that commit), and a `PreToolUse` hook in the verifier’s own agent file that refuses writes outside `claims/` (the project’s, or the same folder in another git worktree of it). A public build is refused while any of its claims is `unsupported`.

## Requirements

Python 3.10+, `git`, the GitHub command line `gh` (logged in), and the book kit `bindmark` (installed with quiresmith). Optional: `mmdc` (Mermaid to SVG). `quiresmith check` says what is missing and how to get it.

## Design

The decisions and the research behind them are in [`docs/adr/`](docs/adr) and [`docs/research/general/`](docs/research/general). What is deliberately not in this release, and the gaps filed for neighbouring tools, is in [`docs/next.md`](docs/next.md).

Seams (one keyword argument each, a working default, a named replacement): `render=` (the book kit for `build` and `lint`: bindmark; Pandoc, Typst or Quarto), `runner=` (the `gh` command line; a GitHub MCP server), `template=` (the built-in template folder; Copier), `install=` (a copy into each Claude home; a Claude Code plugin). v1 has no typeset PDF and no EPUB.

Settings: a project’s `.quiresmith.yaml` may hold `checks:` (laid key by key over the package’s thresholds; its `figures:` section goes to bindmark’s figure lint), `labels:` (merged by name with the package’s label list, which is also the routing table and the issue forms), and two keys for the build:

```yaml
chapters: [preface.md, ch1-tides.md, ch2-pools.md]   # reading order; optional
theme: theme.yaml        # bindmark tokens file (light, dark, fonts, css); optional
```

Without `chapters:`, chapters are read in the book kit’s order: a numeric front-matter `order` first, then natural name order (`ch2` before `ch10`). With it, the listed files come first and any other chapter follows, with a lint warning. The theme’s `css` extends bindmark’s default stylesheet (`replace_css: true` replaces it); `lint` uses the theme’s colours for the figure colour check.


# api.html.md

# API reference

| [`quiresmith`](_autosummary/quiresmith.html.md#module-quiresmith)   | quiresmith: agent primitives that set up and run research-to-publication projects in a GitHub repository.   |
|---------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------|


# _autosummary/quiresmith.html.md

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

| [`base_roles`](_autosummary/quiresmith.html.md#quiresmith.base_roles)([roles_dir])                         | Names of the roles the package ships (or that `roles_dir` holds).                                                |
|--------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|
| [`build`](_autosummary/quiresmith.html.md#quiresmith.build)([path, edition, cut, out, render])        | Build `edition` (`human`, `agent`, or both when omitted) in `cut` (`full` or `public`).                          |
| [`check`](_autosummary/quiresmith.html.md#quiresmith.check)(\*[, which, runner, find_module])         | Check the programs and packages quiresmith needs; say how to fix what is missing.                                |
| [`check_claims`](_autosummary/quiresmith.html.md#quiresmith.check_claims)([path, settings])                  | Check every ledger under `claims/`; return a report with counts by status.                                       |
| [`check_commit`](_autosummary/quiresmith.html.md#quiresmith.check_commit)([path, rev, settings, runner])     | Check one commit against the change rule.                                                                        |
| [`check_map`](_autosummary/quiresmith.html.md#quiresmith.check_map)([project, target, settings])          | Compare the map with the folders and with `target`; return a report.                                             |
| [`file_status`](_autosummary/quiresmith.html.md#quiresmith.file_status)(path)                               | `missing`, `generated` (hash matches), `hand-edited` or `foreign` (no stamp).                                    |
| [`init`](_autosummary/quiresmith.html.md#quiresmith.init)([path, title, summary, create_repo, ...])  | Scaffold a project at `path` (new or existing), then [`sync()`](_autosummary/quiresmith.html.md#quiresmith.sync) it. |
| [`install_skills`](_autosummary/quiresmith.html.md#quiresmith.install_skills)(\*[, home, force, dry_run, ...]) | Copy the user-level skills into `home` (default: every Claude home on this machine).                             |
| [`label_commands`](_autosummary/quiresmith.html.md#quiresmith.label_commands)(entries, \*[, repo])             | One <br/><br/>```<br/>``<br/>```<br/><br/>gh label create .                                                      |
| [`label_set`](_autosummary/quiresmith.html.md#quiresmith.label_set)([project])                            | The kinds of work: the package's labels merged by name with the project's `labels:`.                             |
| [`labels`](_autosummary/quiresmith.html.md#quiresmith.labels)([path, repo, dry_run, runner])           | Apply the label list to the repository at `path` (or `repo`, as `owner/name`).                                   |
| [`load_settings`](_autosummary/quiresmith.html.md#quiresmith.load_settings)([project])                        | The check settings: `data/checks.yaml` with the project's `checks:` over it.                                     |
| [`lint`](_autosummary/quiresmith.html.md#quiresmith.lint)([path, settings, render])                  | Run every check on the project at `path` and return one report.                                                  |
| [`render_role`](_autosummary/quiresmith.html.md#quiresmith.render_role)(role[, overlay, roles_dir, limits]) | The text of `.claude/agents/<role>.md` for a base and an (optional) overlay.                                     |
| [`sync`](_autosummary/quiresmith.html.md#quiresmith.sync)([path, force])                             | Regenerate every tool-owned file: the map region, issue forms, agents, skills, hook.                             |
| [`team_add`](_autosummary/quiresmith.html.md#quiresmith.team_add)(role[, text, project, kind, ...])      | Add ONE item to a role's overlay and record it in the ledger.                                                    |
| [`team_check`](_autosummary/quiresmith.html.md#quiresmith.team_check)([project, settings, roles_dir, ...]) | Check the team without writing: overlays, hand edits, roles behind the installed base.                           |
| [`team_render`](_autosummary/quiresmith.html.md#quiresmith.team_render)([project, roles, force, ...])       | Render every role agent and project skill into `project/.claude/`.                                               |
| [`team_retire`](_autosummary/quiresmith.html.md#quiresmith.team_retire)(role, item_id, \*[, project, ...])  | Retire one overlay item (it stays in the file, with `status: retired`).                                          |
| [`team_upgrade`](_autosummary/quiresmith.html.md#quiresmith.team_upgrade)([project])                         | Render every role and skill from the installed base and move their pinned versions.                              |
| [`write_map`](_autosummary/quiresmith.html.md#quiresmith.write_map)([project, target])                    | Regenerate the map region of `target`.                                                                           |

### Exceptions

| [`QuiresmithError`](_autosummary/quiresmith.html.md#quiresmith.QuiresmithError)   | An expected failure: what was asked cannot be done.   |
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

Scaffold a project at `path` (new or existing), then [`sync()`](_autosummary/quiresmith.html.md#quiresmith.sync) it. Idempotent.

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

| [`claims`](_autosummary/quiresmith.claims.html.md#module-quiresmith.claims)     | `quiresmith claims check`: the claim ledger's data rules and its change rule (ADR 0004).                   |
|--------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------|
| [`install`](_autosummary/quiresmith.install.html.md#module-quiresmith.install)   | `quiresmith install-skills`: put the bootstrap skill where Claude Code finds it before any project exists. |
| [`kit`](_autosummary/quiresmith.kit.html.md#module-quiresmith.kit)           | The one place quiresmith talks to the book kit, `bindmark`.                                                |
| [`repomap`](_autosummary/quiresmith.repomap.html.md#module-quiresmith.repomap)   | `quiresmith map`: `map.yaml` is the single source; `AGENTS.md` shows it.                                   |
| [`scaffold`](_autosummary/quiresmith.scaffold.html.md#module-quiresmith.scaffold) | `quiresmith init` and `quiresmith sync`: lay out a project, then keep its tool-owned files current.        |
| [`settings`](_autosummary/quiresmith.settings.html.md#module-quiresmith.settings) | One loader for a project's settings: the package's defaults with the project's overrides laid over them.   |
| [`team`](_autosummary/quiresmith.team.html.md#module-quiresmith.team)         | `quiresmith team`: render role agents and project skills from a base plus an overlay.                      |
| [`tools`](_autosummary/quiresmith.tools.html.md#module-quiresmith.tools)       | The verbs quiresmith offers, as plain functions: the single list every surface is made from.               |
| [`util`](_autosummary/quiresmith.util.html.md#module-quiresmith.util)         | Shared helpers: package data, YAML and front matter, file writes, and the runner seam.                     |


# _autosummary/quiresmith.claims.html.md

# quiresmith.claims

`quiresmith claims check`: the claim ledger’s data rules and its change rule (ADR 0004).

A ledger is one JSON Lines file per output file, `claims/<file-stem>.jsonl`, one row
per factual claim as used there:

```default
{"id": "c-0001", "text": "...", "where": {"file": "chapters/01-x.md",
 "quote": {"exact": "...", "prefix": "...", "suffix": "..."}},
 "sources": [{"key": "doe2020", "locator": "p. 4", "quote": {"exact": "..."}}],
 "status": "unchecked", "written_by": "main", "checked_by": null,
 "checked_at": null, "note": ""}
```

Data rules ([`check()`](_autosummary/quiresmith.claims.html.md#quiresmith.claims.check)): whoever drafts writes `unchecked` rows only; any other
status needs `checked_by` equal to the verifier’s name and different from
`written_by`, and a `checked_at` date; `supported` needs a stored source quote,
found in the source’s cached text when `sources/text/<key>.txt` exists; source keys
must be in `sources/sources.json`; the claim’s own quote must still be in its file.

Change rule ([`check_commit()`](_autosummary/quiresmith.claims.html.md#quiresmith.claims.check_commit)): a commit that moves any row to a checked status
must be the verifier’s (its message carries the verifier trailer), and a verifier
commit may touch only `claims/`.

### Module Attributes

| [`CHECKED`](_autosummary/quiresmith.claims.html.md#quiresmith.claims.CHECKED)   | Statuses only the verifier may set.   |
|------------------------------------------------------------|---------------------------------------|

### Functions

| [`check`](_autosummary/quiresmith.claims.html.md#quiresmith.claims.check)([path, settings])                           | Check every ledger under `claims/`; return a report with counts by status.   |
|----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|
| [`check_rows`](_autosummary/quiresmith.claims.html.md#quiresmith.claims.check_rows)(rows, \*, ledger[, project, settings]) | Findings for `(line, row)` pairs from one ledger file.                       |
| [`check_commit`](_autosummary/quiresmith.claims.html.md#quiresmith.claims.check_commit)([path, rev, settings, runner])       | Check one commit against the change rule.                                    |

### quiresmith.claims.CHECKED *= ('supported', 'unsupported', 'unverifiable', 'contested')*

Statuses only the verifier may set.

### quiresmith.claims.check(path='.', `*`, settings=None)

Check every ledger under `claims/`; return a report with counts by status.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.claims.check_commit(path='.', \*, rev='HEAD', settings=None, runner=<function subprocess_runner>)

Check one commit against the change rule. Needs `git`.

Errors: a commit without the verifier trailer that moves a row to a checked status
(or changes a checked row), and a commit with the trailer that touches anything
outside `claims/`.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.claims.check_rows(rows, `*`, ledger, project='.', settings=None)

Findings for `(line, row)` pairs from one ledger file.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)]


# _autosummary/quiresmith.install.html.md

# quiresmith.install

`quiresmith install-skills`: put the bootstrap skill where Claude Code finds it before any project exists.

Only the skills in `data/skills/` are installed at user level (today
`quiresmith-setup`, ADR 0002); every other skill is a template in
`data/project_skills/`, rendered into each project by `quiresmith team render` so it
travels with the repository. Installed skills are **copies** with the installing
version written into their front matter: a copy has a version, and a link into a
virtual environment breaks when the environment goes. A copy left by an earlier
quiresmith is replaced; anything else at the same name is a `conflict` and is left
alone unless `force`.

The placing is the `install=` seam, default the vendored
`quiresmith._bundled.install_bundled()`; a Claude Code plugin, or the `skill`
package’s install into other hosts, are its named replacements.

### Module Attributes

| [`STAMP_KEY`](_autosummary/quiresmith.install.html.md#quiresmith.install.STAMP_KEY)   | The front-matter metadata key that marks a copy as installed by quiresmith.   |
|--------------------------------------------------------------|-------------------------------------------------------------------------------|

### Functions

| [`install_skills`](_autosummary/quiresmith.install.html.md#quiresmith.install.install_skills)(\*[, home, force, dry_run, ...])   | Copy the user-level skills into `home` (default: every Claude home on this machine).   |
|----------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| [`user_skills`](_autosummary/quiresmith.install.html.md#quiresmith.install.user_skills)()                                     | Names of the skills installed at user level: the folders of `data/skills/`.            |

### quiresmith.install.STAMP_KEY *= 'quiresmith-version'*

The front-matter metadata key that marks a copy as installed by quiresmith.

### quiresmith.install.install_skills(\*, home=None, force=False, dry_run=False, install=<function install_bundled>)

Copy the user-level skills into `home` (default: every Claude home on this machine).

Idempotent: `ok` when already current. Returns one row per (home, skill).

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)]

### quiresmith.install.user_skills()

Names of the skills installed at user level: the folders of `data/skills/`.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]


# _autosummary/quiresmith.kit.html.md

# quiresmith.kit

The one place quiresmith talks to the book kit, `bindmark`.

`build` and the edition, cut and figure parts of `lint` are bindmark’s work
(ADR 0002, decision 4). quiresmith finds the project’s chapters, title, summary,
`editions.yaml`, theme and figure thresholds, and makes one call. Which chapters a cut
holds, the private-file skip, the fail-closed checks before any write, the remnant
scan and the output layout (`build/<cut>/human/`, `build/<cut>/agent/`) are all
bindmark’s, and so is the default reading order of a folder of chapters
([`chapter_order()`](_autosummary/quiresmith.kit.html.md#quiresmith.kit.chapter_order): front-matter `order`, then natural name order).

The `render=` seam of `quiresmith.build.build()` and `quiresmith.lint.lint()`
is any object with bindmark’s `build` and `lint` functions; its default is the
`bindmark` module. Pandoc with Typst, or Quarto, would replace it.

### Module Attributes

| [`DEFAULT_RENDER`](_autosummary/quiresmith.kit.html.md#quiresmith.kit.DEFAULT_RENDER)   | bindmark: bind Markdown chapters and SVG figures into a book.               |
|-------------------------------------------------------------------|-----------------------------------------------------------------------------|
| [`EDITION_OUTPUTS`](_autosummary/quiresmith.kit.html.md#quiresmith.kit.EDITION_OUTPUTS)  | Which of bindmark's outputs make each edition; `None` asks for all of them. |

### Functions

| [`default_editions_text`](_autosummary/quiresmith.kit.html.md#quiresmith.kit.default_editions_text)()                          | The editions file a new project starts from: bindmark's own (bindmark owns the format).   |
|---------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| [`chapter_order`](_autosummary/quiresmith.kit.html.md#quiresmith.kit.chapter_order)(folder)                            | The chapter files of `folder` in bindmark's reading order; empty when there are none.     |
| [`build_outputs`](_autosummary/quiresmith.kit.html.md#quiresmith.kit.build_outputs)(chapters, \*, out_dir, cut, ...)   | One `render.build` call for an edition (or all outputs); paths returned as strings.       |
| [`lint_kit`](_autosummary/quiresmith.kit.html.md#quiresmith.kit.lint_kit)(chapters, \*, project[, editions, ...]) | Edition, cut and figure checks of the chapters, from `render.lint`.                       |
| [`as_finding`](_autosummary/quiresmith.kit.html.md#quiresmith.kit.as_finding)(f)                                    | A bindmark finding (code, severity, path, line, message, section) in quiresmith's shape.  |

### quiresmith.kit.DEFAULT_RENDER *= <module 'bindmark' from '/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/bindmark/_\_init_\_.py'>*

bindmark itself.

* **Type:**
  The default of the `render=` seam

### quiresmith.kit.EDITION_OUTPUTS *= {'agent': ('agent',), 'human': ('chapters', 'book', 'print'), None: None}*

Which of bindmark’s outputs make each edition; `None` asks for all of them.

### quiresmith.kit.as_finding(f)

A bindmark finding (code, severity, path, line, message, section) in quiresmith’s shape.

```pycon
>>> as_finding({"code": "density", "severity": "warning", "path": "chapters/a.md",
...             "line": 3, "message": "few figures", "section": "Intro"})
{'level': 'warning', 'rule': 'density', 'message': 'few figures', 'file': 'chapters/a.md', 'line': 3, 'section': 'Intro'}
```

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.kit.build_outputs(chapters, \*, out_dir, cut, edition, title, summary='', editions=None, theme=None, render=<module 'bindmark' from '/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/bindmark/_\_init_\_.py'>)

One `render.build` call for an edition (or all outputs); paths returned as strings.

`theme` is a tokens file or stylesheet (bindmark’s `theme=`); `None` is the
kit’s built-in theme.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.kit.chapter_order(folder)

The chapter files of `folder` in bindmark’s reading order; empty when there are none.

Front-matter `order` first, then natural name order (`ch2` before `ch10`);
`README.md` and names starting with `_` or `.` are not chapters.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`Path`](https://docs.python.org/3/library/pathlib.html#pathlib.Path)]

### quiresmith.kit.default_editions_text()

The editions file a new project starts from: bindmark’s own (bindmark owns the format).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.kit.lint_kit(chapters, \*, project, editions=None, thresholds=None, theme=None, render=<module 'bindmark' from '/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/bindmark/_\_init_\_.py'>)

Edition, cut and figure checks of the chapters, from `render.lint`.

Returns `{"findings": [...], "chapters": [{"file", "stats"}, ...]}`: the findings
in quiresmith’s shape, and the kit’s per-chapter statistics (visible words,
figures, figures per 1000 words, longest run without a visual, …) in chapter
order, with project-relative POSIX paths.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)


# _autosummary/quiresmith.repomap.html.md

# quiresmith.repomap

`quiresmith map`: `map.yaml` is the single source; `AGENTS.md` shows it.

The map lists each top-level area (what it holds, the kinds of issue that touch it,
the roles that write there, its rule file). [`write_map()`](_autosummary/quiresmith.repomap.html.md#quiresmith.repomap.write_map) renders two tables into
`AGENTS.md` between two markers, leaving everything outside them to the project:
“where things go” from the areas, and “who does what” from the routes carried by the
label list ([`quiresmith.settings.label_set()`](_autosummary/quiresmith.settings.html.md#quiresmith.settings.label_set), the one list of kinds).
[`check_map()`](_autosummary/quiresmith.repomap.html.md#quiresmith.repomap.check_map) compares the map with the folders, the labels and the file.

### Functions

| [`load_map`](_autosummary/quiresmith.repomap.html.md#quiresmith.repomap.load_map)(project)                      | The project's `map.yaml`, validated.                                                  |
|-----------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------|
| [`render_tables`](_autosummary/quiresmith.repomap.html.md#quiresmith.repomap.render_tables)(map_data[, routes])      | The Markdown that goes between the markers; `routes` default to the package's labels. |
| [`write_map`](_autosummary/quiresmith.repomap.html.md#quiresmith.repomap.write_map)([project, target])           | Regenerate the map region of `target`.                                                |
| [`check_map`](_autosummary/quiresmith.repomap.html.md#quiresmith.repomap.check_map)([project, target, settings]) | Compare the map with the folders and with `target`; return a report.                  |
| [`validate_map`](_autosummary/quiresmith.repomap.html.md#quiresmith.repomap.validate_map)(data)                     | Problems with a map against `data/map.schema.json` (the subset it uses).              |

### quiresmith.repomap.check_map(project='.', `*`, target='AGENTS.md', settings=None)

Compare the map with the folders and with `target`; return a report.

Errors: a top-level folder with no entry, an entry whose folder is missing (unless
`generated`), a kind that is not a label, a table that differs from what the map
generates. Warnings: a root
file over the line limit, a `CLAUDE.md` that does not import `AGENTS.md`, a rule
file whose `paths` do not cover its area.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.repomap.load_map(project)

The project’s `map.yaml`, validated. Raises if it is missing or malformed.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.repomap.render_tables(map_data, routes=None)

The Markdown that goes between the markers; `routes` default to the package’s labels.

```pycon
>>> print(render_tables({"areas": [{"path": "notes/", "holds": "Notes."}]},
...                     {"idea": {"to": "main"}}).splitlines()[6])
| `notes/` | Notes. |  |  |  |
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.repomap.validate_map(data)

Problems with a map against `data/map.schema.json` (the subset it uses).

```pycon
>>> validate_map({"areas": [{"path": "notes/", "holds": "notes"}]})
[]
>>> validate_map({"areas": [{"path": "notes", "holds": "x", "color": 1}]})
["area 'notes': path must end with '/'", "area 'notes': unknown key 'color'"]
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### quiresmith.repomap.write_map(project='.', `*`, target='AGENTS.md')

Regenerate the map region of `target`. Idempotent; text outside the markers is kept.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)


# _autosummary/quiresmith.scaffold.html.md

# quiresmith.scaffold

`quiresmith init` and `quiresmith sync`: lay out a project, then keep its tool-owned files current.

Every file the scaffold writes belongs to one of two classes (ADR 0002):

- **project-owned**, written once and never touched again: chapters, notes, the
  README, `map.yaml`, `editions.yaml`, rule files, overlays. [`init()`](_autosummary/quiresmith.scaffold.html.md#quiresmith.scaffold.init) creates
  such a file only when it is missing, so running it in a folder that already has
  content (adopting a manuscript) moves and overwrites nothing.
- **tool-owned**, regenerated from data by [`sync()`](_autosummary/quiresmith.scaffold.html.md#quiresmith.scaffold.sync): the map region of
  `AGENTS.md`, the issue forms, the rendered agents, skills and hook. An issue form,
  agent, skill or hook file that quiresmith did not write, or that was edited since, is
  kept and reported (`--force` replaces it): an adopted repository’s own issue forms
  stay as they are.

The template is a folder (`data/template`) whose `dot-` prefixed names become
dot-names, with `$title`-style placeholders filled by [`string.Template`](https://docs.python.org/3/library/string.html#string.Template).
That folder is the `template=` seam; Copier is its named replacement.

A `.gitkeep` (which only keeps an empty folder in git) is written only into a folder
that is missing or empty: an adopted folder that already holds files gets none.

### Functions

| [`init`](_autosummary/quiresmith.scaffold.html.md#quiresmith.scaffold.init)([path, title, summary, create_repo, ...])   | Scaffold a project at `path` (new or existing), then [`sync()`](_autosummary/quiresmith.scaffold.html.md#quiresmith.scaffold.sync) it.   |
|---------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| [`sync`](_autosummary/quiresmith.scaffold.html.md#quiresmith.scaffold.sync)([path, force])                              | Regenerate every tool-owned file: the map region, issue forms, agents, skills, hook.                               |
| [`slugify`](_autosummary/quiresmith.scaffold.html.md#quiresmith.scaffold.slugify)(text)                                    | A repository-friendly name.                                                                                        |

### quiresmith.scaffold.init(path='.', \*, title=None, summary='', create_repo=False, owner=None, public=False, dry_run=False, template=None, runner=<function subprocess_runner>)

Scaffold a project at `path` (new or existing), then [`sync()`](_autosummary/quiresmith.scaffold.html.md#quiresmith.scaffold.sync) it. Idempotent.

`create_repo` also runs `git init` (when needed) and
`gh repo create [OWNER/]NAME --private --source PATH`; `public` makes it public,
which a project with private spans must never be. `dry_run` reports what would be
created and the commands that would run, and touches nothing.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.scaffold.slugify(text)

A repository-friendly name.

```pycon
>>> slugify("A Field Guide to Tidal Pools!")
'a-field-guide-to-tidal-pools'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.scaffold.sync(path='.', `*`, force=False)

Regenerate every tool-owned file: the map region, issue forms, agents, skills, hook.

Never touches a project-owned file (`.quiresmith.yaml` included: the versions the
team was rendered from are in `team/team.yaml`), and keeps an issue form, agent,
skill or hook file that quiresmith did not write or that was edited since, unless
`force` (which replaces all of them).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)


# _autosummary/quiresmith.settings.html.md

# quiresmith.settings

One loader for a project’s settings: the package’s defaults with the project’s overrides laid over them.

A project’s own settings live in `.quiresmith.yaml` (which also records the answers
given at setup). Two sections override package data:

- `checks:` is merged key by key over `data/checks.yaml` (thresholds and limits
  of every check; its `figures:` section goes to bindmark’s figure lint);
- `labels:` is merged **by name** with `data/labels.yaml`: an entry with a known
  name replaces the fields it gives, an entry with a new name is added. The project
  never has to copy the package’s list.

Two more keys shape the build:

- `chapters:` is the reading order, a list of file names in `chapters/`
  (`quiresmith.lint.chapter_files()`); without it, the book kit’s order applies
  (front-matter `order`, then natural name order);
- `theme:` is a tokens file (or a stylesheet) for the book kit, relative to the
  project root ([`theme_path()`](_autosummary/quiresmith.settings.html.md#quiresmith.settings.theme_path)).

Every check takes the merged result through one `settings` argument, so a caller
can also hand one in directly.

### Module Attributes

| [`CONFIG_FILE`](_autosummary/quiresmith.settings.html.md#quiresmith.settings.CONFIG_FILE)   | The project's own settings file, at its root.   |
|----------------------------------------------------------------|-------------------------------------------------|

### Functions

| [`project_config`](_autosummary/quiresmith.settings.html.md#quiresmith.settings.project_config)(project)       | The project's `.quiresmith.yaml` as a mapping (empty when there is none).            |
|--------------------------------------------------------------------------------|--------------------------------------------------------------------------------------|
| [`load_settings`](_autosummary/quiresmith.settings.html.md#quiresmith.settings.load_settings)([project])      | The check settings: `data/checks.yaml` with the project's `checks:` over it.         |
| [`label_set`](_autosummary/quiresmith.settings.html.md#quiresmith.settings.label_set)([project])          | The kinds of work: the package's labels merged by name with the project's `labels:`. |
| [`routes`](_autosummary/quiresmith.settings.html.md#quiresmith.settings.routes)([project, labels])     | `{kind: {to, then}}` for every label that carries a route.                           |
| [`merge`](_autosummary/quiresmith.settings.html.md#quiresmith.settings.merge)(base, over)             | `over` laid over `base`: mappings merge key by key, anything else is replaced.       |
| [`theme_path`](_autosummary/quiresmith.settings.html.md#quiresmith.settings.theme_path)(project[, config]) | The project's `theme:` file (relative to the project root), or `None` when unset.    |

### quiresmith.settings.CONFIG_FILE *= '.quiresmith.yaml'*

The project’s own settings file, at its root.

### quiresmith.settings.label_set(project=None)

The kinds of work: the package’s labels merged by name with the project’s `labels:`.

```pycon
>>> [e["name"] for e in label_set()][:3]
['idea', 'research', 'verify']
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)]

### quiresmith.settings.load_settings(project=None)

The check settings: `data/checks.yaml` with the project’s `checks:` over it.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.settings.merge(base, over)

`over` laid over `base`: mappings merge key by key, anything else is replaced.

```pycon
>>> merge({"a": {"x": 1, "y": 2}, "b": 1}, {"a": {"y": 3}})
{'a': {'x': 1, 'y': 3}, 'b': 1}
```

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

### quiresmith.settings.project_config(project)

The project’s `.quiresmith.yaml` as a mapping (empty when there is none).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.settings.routes(project=None, `*`, labels=None)

`{kind: {to, then}}` for every label that carries a route.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.settings.theme_path(project, config=None)

The project’s `theme:` file (relative to the project root), or `None` when unset.

Raises [`QuiresmithError`](_autosummary/quiresmith.util.html.md#quiresmith.util.QuiresmithError) when the file is named but missing.

* **Return type:**
  [`Path`](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [`None`](https://docs.python.org/3/builtins/constants.html#None)


# _autosummary/quiresmith.team.html.md

# quiresmith.team

`quiresmith team`: render role agents and project skills from a base plus an overlay.

ADR 0001 in code. Each role has a **base** in the package (`data/roles/<role>/agent.md`
for front-matter defaults, `core.md` for the procedure) and, in the project, an
itemized **overlay** (`team/overlays/<role>.yaml`). [`render()`](_autosummary/quiresmith.team.html.md#quiresmith.team.render) writes base plus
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

| [`project_skills`](_autosummary/quiresmith.team.html.md#quiresmith.team.project_skills)([skills_dir])                      | The skills rendered into every project: the folders of `data/project_skills/`.         |
|----------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| [`upgrade`](_autosummary/quiresmith.team.html.md#quiresmith.team.upgrade)([project])                                | Render every role and skill from the installed base and move their pinned versions.    |
| [`base_roles`](_autosummary/quiresmith.team.html.md#quiresmith.team.base_roles)([roles_dir])                           | Names of the roles the package ships (or that `roles_dir` holds).                      |
| [`render_role`](_autosummary/quiresmith.team.html.md#quiresmith.team.render_role)(role[, overlay, roles_dir, limits])   | The text of `.claude/agents/<role>.md` for a base and an (optional) overlay.           |
| [`file_status`](_autosummary/quiresmith.team.html.md#quiresmith.team.file_status)(path)                                 | `missing`, `generated` (hash matches), `hand-edited` or `foreign` (no stamp).          |
| [`lint_overlay`](_autosummary/quiresmith.team.html.md#quiresmith.team.lint_overlay)(overlay, base_meta, base_body, \*)   | Findings for one overlay against its base: schema, ids, anchors, budget, widening.     |
| [`render`](_autosummary/quiresmith.team.html.md#quiresmith.team.render)([project, roles, force, upgrade, by, ...]) | Render every role agent and project skill into `project/.claude/`.                     |
| [`check`](_autosummary/quiresmith.team.html.md#quiresmith.team.check)([project, settings, roles_dir, skills_dir]) | Check the team without writing: overlays, hand edits, roles behind the installed base. |
| [`add`](_autosummary/quiresmith.team.html.md#quiresmith.team.add)(role[, text, project, kind, heading, ...])    | Add ONE item to a role's overlay and record it in the ledger.                          |
| [`retire`](_autosummary/quiresmith.team.html.md#quiresmith.team.retire)(role, item_id, \*[, project, reason, by])  | Retire one overlay item (it stays in the file, with `status: retired`).                |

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


# _autosummary/quiresmith.tools.html.md

# quiresmith.tools

The verbs quiresmith offers, as plain functions: the single list every surface is made from.

The command line (`quiresmith.__main__`) is generated from [`COMMANDS`](_autosummary/quiresmith.tools.html.md#quiresmith.tools.COMMANDS); an
MCP or HTTP surface would wrap the same functions. Each takes a project path first
and returns plain data (dicts and lists), so a surface only has to print or serialize.
Seam arguments (`runner`, `render`, `kit`, …) are for Python callers and
are hidden from the command line.

### Module Attributes

| [`COMMANDS`](_autosummary/quiresmith.tools.html.md#quiresmith.tools.COMMANDS)   | The command tree.                                                                                                                                 |
|-------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------|
| [`HIDDEN`](_autosummary/quiresmith.tools.html.md#quiresmith.tools.HIDDEN)     | the seams (`render`, `runner`, `template`, `install`), the merged `settings`, and test hooks (`which`, `find_module`, `roles_dir`, `skills_dir`). |

### Functions

| [`map_`](_autosummary/quiresmith.tools.html.md#quiresmith.tools.map_)([path, check])                                | Write the map tables into AGENTS.md from map.yaml; with --check, only compare.            |
|-----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| [`team_render`](_autosummary/quiresmith.tools.html.md#quiresmith.tools.team_render)([path, role, force])                   | Render role agents and project skills from the package bases and team/overlays/.          |
| [`team_upgrade`](_autosummary/quiresmith.tools.html.md#quiresmith.tools.team_upgrade)([path, role, force])                  | Render roles and skills from the installed base and move their pinned versions.           |
| [`team_check`](_autosummary/quiresmith.tools.html.md#quiresmith.tools.team_check)([path])                                 | Report hand-edited generated files, overlay problems and roles behind the installed base. |
| [`team_add`](_autosummary/quiresmith.tools.html.md#quiresmith.tools.team_add)(role[, text, path, kind, heading, ...])   | Add one overlay item to ROLE (kind add|override|remove), with its reason and origin.      |
| [`team_retire`](_autosummary/quiresmith.tools.html.md#quiresmith.tools.team_retire)(role, item_id, \*[, path, reason, by]) | Retire one overlay item of ROLE.                                                          |
| [`claims_check`](_autosummary/quiresmith.tools.html.md#quiresmith.tools.claims_check)([path, commit])                       | Check the claim ledgers' data rules; with --commit REV, check that commit's change rule.  |

### quiresmith.tools.COMMANDS *= {'build': <function build>, 'check': <function check>, 'claims': {'check': <function claims_check>}, 'init': <function init>, 'install-skills': <function install_skills>, 'labels': <function labels>, 'lint': <function lint>, 'map': <function map_>, 'sync': <function sync>, 'team': {'add': <function team_add>, 'check': <function team_check>, 'render': <function team_render>, 'retire': <function team_retire>, 'upgrade': <function team_upgrade>}}*

The command tree. A callable is a command; a mapping is a group.

### quiresmith.tools.HIDDEN *= ('render', 'runner', 'template', 'install', 'settings', 'which', 'find_module', 'roles_dir', 'skills_dir')*

the seams (`render`,
`runner`, `template`, `install`), the merged `settings`, and test hooks
(`which`, `find_module`, `roles_dir`, `skills_dir`).

* **Type:**
  Keyword arguments that are not command-line options

### quiresmith.tools.claims_check(path='.', `*`, commit=None)

Check the claim ledgers’ data rules; with –commit REV, check that commit’s change rule.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.tools.map_(path='.', `*`, check=False)

Write the map tables into AGENTS.md from map.yaml; with –check, only compare.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.tools.team_add(role, text='', `*`, path='.', kind='add', heading=None, quote=None, reason='', origin='', cls='instance', by='team-skill')

Add one overlay item to ROLE (kind add|override|remove), with its reason and origin.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.tools.team_check(path='.')

Report hand-edited generated files, overlay problems and roles behind the installed base.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.tools.team_render(path='.', `*`, role=None, force=False)

Render role agents and project skills from the package bases and team/overlays/.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.tools.team_retire(role, item_id, `*`, path='.', reason='', by='team-skill')

Retire one overlay item of ROLE.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.tools.team_upgrade(path='.', `*`, role=None, force=False)

Render roles and skills from the installed base and move their pinned versions.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)


# _autosummary/quiresmith.util.html.md

# quiresmith.util

Shared helpers: package data, YAML and front matter, file writes, and the runner seam.

Everything here is used by more than one module. The `runner` is the one way the
package reaches external programs (`gh`, `git`): a callable taking an argument
list and returning an object with `returncode`, `stdout` and `stderr`, so a
test or a caller can swap it without patching `subprocess`.

### Module Attributes

| [`DATA`](_autosummary/quiresmith.util.html.md#quiresmith.util.DATA)   | labels, routes, roles, skills, templates.   |
|---------------------------------------------------------|---------------------------------------------|
| [`Runner`](_autosummary/quiresmith.util.html.md#quiresmith.util.Runner) | `runner(argv) -> CompletedProcess`-like.    |

### Functions

| [`data_path`](_autosummary/quiresmith.util.html.md#quiresmith.util.data_path)(\*parts)                       | Path of a file or folder in the package data.                                     |
|-------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------|
| [`read_yaml`](_autosummary/quiresmith.util.html.md#quiresmith.util.read_yaml)(path[, default])               | Parse a YAML file; `default` when it does not exist or is empty.                  |
| [`dump_yaml`](_autosummary/quiresmith.util.html.md#quiresmith.util.dump_yaml)(value)                         | YAML text that keeps key order and reads like a person wrote it.                  |
| [`split_front_matter`](_autosummary/quiresmith.util.html.md#quiresmith.util.split_front_matter)(text)                 | `(front matter, body)` of a Markdown text; `({}, text)` when it has none.         |
| [`join_front_matter`](_autosummary/quiresmith.util.html.md#quiresmith.util.join_front_matter)(meta, body)            | Inverse of [`split_front_matter()`](_autosummary/quiresmith.util.html.md#quiresmith.util.split_front_matter). |
| [`sha256_text`](_autosummary/quiresmith.util.html.md#quiresmith.util.sha256_text)(text)                        | Hex SHA-256 of a text.                                                            |
| [`append_jsonl`](_autosummary/quiresmith.util.html.md#quiresmith.util.append_jsonl)(path, rows)                 | Append rows to a JSON Lines file (created if missing).                            |
| [`read_jsonl`](_autosummary/quiresmith.util.html.md#quiresmith.util.read_jsonl)(path)                         | `(line number, parsed row)` for each non-blank line.                              |
| [`rel_posix`](_autosummary/quiresmith.util.html.md#quiresmith.util.rel_posix)(path, root)                    | `path` relative to `root` in POSIX form, so reports read the same on every OS.    |
| [`subprocess_runner`](_autosummary/quiresmith.util.html.md#quiresmith.util.subprocess_runner)(argv, \*[, cwd])       | The default runner: run `argv`, capture text output, never raise on status.       |
| [`utc_now`](_autosummary/quiresmith.util.html.md#quiresmith.util.utc_now)()                                | The current UTC time, to the second, ISO 8601 with a `Z`.                         |
| [`package_version`](_autosummary/quiresmith.util.html.md#quiresmith.util.package_version)()                        | The installed quiresmith version, or `0+unknown` from a bare checkout.            |
| [`finding`](_autosummary/quiresmith.util.html.md#quiresmith.util.finding)(level, rule, message, \*\*where) | One check result: `level` is `error`, `warning` or `note`.                        |
| [`report`](_autosummary/quiresmith.util.html.md#quiresmith.util.report)(findings, \*\*extra)              | A check report: `ok` is false when any finding is an error.                       |

### Exceptions

| [`QuiresmithError`](_autosummary/quiresmith.util.html.md#quiresmith.util.QuiresmithError)   | An expected failure: what was asked cannot be done.   |
|--------------------------------------------------------------------|-------------------------------------------------------|

### quiresmith.util.DATA *= PosixPath('/home/runner/work/quiresmith/quiresmith/quiresmith/data')*

labels, routes, roles, skills, templates.

* **Type:**
  The package’s data folder

### *exception* quiresmith.util.QuiresmithError

Bases: [`Exception`](https://docs.python.org/3/builtins/exceptions.html#Exception)

An expected failure: what was asked cannot be done. Shown as one line.

### quiresmith.util.Runner

`runner(argv) -> CompletedProcess`-like.

* **Type:**
  How external programs are run

alias of [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]], [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### quiresmith.util.append_jsonl(path, rows)

Append rows to a JSON Lines file (created if missing). Returns how many.

* **Return type:**
  [`int`](https://docs.python.org/3/builtins/functions.html#int)

### quiresmith.util.data_path(\*parts)

Path of a file or folder in the package data.

```pycon
>>> data_path("labels.yaml").name
'labels.yaml'
```

* **Return type:**
  [`Path`](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

### quiresmith.util.dump_yaml(value)

YAML text that keeps key order and reads like a person wrote it.

```pycon
>>> dump_yaml({"b": 1, "a": [1, 2]})
'b: 1\na:\n- 1\n- 2\n'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.util.finding(level, rule, message, \*\*where)

One check result: `level` is `error`, `warning` or `note`.

```pycon
>>> finding("error", "id-duplicate", "two notes share id n1", file="notes/a.md")
{'level': 'error', 'rule': 'id-duplicate', 'message': 'two notes share id n1', 'file': 'notes/a.md'}
```

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.util.join_front_matter(meta, body)

Inverse of [`split_front_matter()`](_autosummary/quiresmith.util.html.md#quiresmith.util.split_front_matter).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.util.package_version()

The installed quiresmith version, or `0+unknown` from a bare checkout.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.util.read_jsonl(path)

`(line number, parsed row)` for each non-blank line.

A line that is not JSON yields `(n, ValueError)` instead of raising, so a
checker can report every bad line at once.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]]

### quiresmith.util.read_yaml(path, default=None)

Parse a YAML file; `default` when it does not exist or is empty.

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

### quiresmith.util.rel_posix(path, root)

`path` relative to `root` in POSIX form, so reports read the same on every OS.

A path outside `root` is returned whole, still with forward slashes.

```pycon
>>> rel_posix("/p/notes/a.md", "/p")
'notes/a.md'
>>> rel_posix("/elsewhere/b.md", "/p")
'/elsewhere/b.md'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.util.report(findings, \*\*extra)

A check report: `ok` is false when any finding is an error.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.util.sha256_text(text)

Hex SHA-256 of a text.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.util.split_front_matter(text)

`(front matter, body)` of a Markdown text; `({}, text)` when it has none.

```pycon
>>> split_front_matter("---\nname: x\n---\nbody\n")
({'name': 'x'}, 'body\n')
```

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### quiresmith.util.subprocess_runner(argv, `*`, cwd=None)

The default runner: run `argv`, capture text output, never raise on status.

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

### quiresmith.util.utc_now()

The current UTC time, to the second, ISO 8601 with a `Z`.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)


# ai-agents.html.md

# For AI agents

`quiresmith` ships artifacts for coding agents alongside its code. This page lists
them, says where each lives in the repository, and points at the
machine-readable copies of this documentation.

## Skills

Skills are folders holding a `SKILL.md` (the [Agent Skills](https://agentskills.io) format): a description that tells an agent when to use it and a body with the procedure. Install one into your agent with `gh skill` (any host: `--agent claude-code`, `copilot`, `cursor`, `codex`, `gemini`), or use the copy bundled in the wheel.

### `quiresmith-setup`

Set up a research-to-publication project (a book, a long report, a series of articles) as a GitHub repository run by agents. Use when someone says “I want to write X”, “start a book project”, “set up a writing project”, “new research project”, “make this folder a quiresmith project”, or wants an existing manuscript folder adopted with labels, a map for agents and a team of role agents. Interviews briefly, then runs quiresmith check, init, labels and team render.

```bash
gh skill install thorwhalen/quiresmith quiresmith-setup --agent claude-code
```

Source: [`quiresmith/data/skills/quiresmith-setup`](https://github.com/thorwhalen/quiresmith/tree/HEAD/quiresmith/data/skills/quiresmith-setup) (bundled with the pip package).

The bundled skills are also on disk after `pip install quiresmith`, under the package’s `data/skills/` directory; link them into an agent without network access with `skill link-skills <that directory>`.

## Instruction files

Files agents read before working in this repository.

- [`CLAUDE.md`](https://github.com/thorwhalen/quiresmith/tree/HEAD/CLAUDE.md): read by Claude Code

## Machine-readable documentation

This site publishes the same documentation in forms that fit an agent’s context window:

- [`llms.txt`](https://thorwhalen.github.io/quiresmith/llms.txt): an index of every page with a one-line description ([llms.txt](https://llmstxt.org) format)
- [`quiresmith.md`](https://thorwhalen.github.io/quiresmith/quiresmith.md): the whole documentation as one Markdown file
- `<page>.html.md`: a rendered Markdown twin of every page, advertised from each page’s `<head>` with `<link rel="alternate" type="text/markdown">`
- [`objects.inv`](https://thorwhalen.github.io/quiresmith/objects.inv): the Sphinx inventory: a symbol-to-URL index (`sphobjinv convert plain objects.inv -`)


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-23 14:52 UTC** from commit 47e5079 on branch main, for **quiresmith 0.0.5** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 47e5079f56e57da55c629b8dfdddfcf04ec159eb |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/quiresmith |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/quiresmith                                                         |
| Run          | 51360906533                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 47e5079f56e57da55c629b8dfdddfcf04ec159eb (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.26  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                             |
|---------------|-----------------------------|
| theme         | auto (Sphinx theme shibuya) |
| accent        | #414f9f                     |
| api_generator | autosummary                 |
| ignore        | tests/, scrap/, examples/   |
| agent_outputs | true                        |
| aggregates    | md                          |
| ai_artifacts  | true                        |

## Package on PyPI

Latest release: 0.0.5, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/quiresmith && cd quiresmith
git checkout 47e5079f56e57da55c629b8dfdddfcf04ec159eb
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


