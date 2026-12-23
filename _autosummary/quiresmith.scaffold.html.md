# quiresmith.scaffold

`quiresmith init` and `quiresmith sync`: lay out a project, then keep its tool-owned files current.

Every file the scaffold writes belongs to one of two classes (ADR 0002):

- **project-owned**, written once and never touched again: chapters, notes, the
  README, `map.yaml`, `editions.yaml`, rule files, overlays. [`init()`](#quiresmith.scaffold.init) creates
  such a file only when it is missing, so running it in a folder that already has
  content (adopting a manuscript) moves and overwrites nothing.
- **tool-owned**, regenerated from data by [`sync()`](#quiresmith.scaffold.sync): the map region of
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

| [`init`](#quiresmith.scaffold.init)([path, title, summary, create_repo, ...])   | Scaffold a project at `path` (new or existing), then [`sync()`](#quiresmith.scaffold.sync) it.   |
|---------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| [`sync`](#quiresmith.scaffold.sync)([path, force])                              | Regenerate every tool-owned file: the map region, issue forms, agents, skills, hook.                               |
| [`slugify`](#quiresmith.scaffold.slugify)(text)                                    | A repository-friendly name.                                                                                        |

### quiresmith.scaffold.init(path='.', \*, title=None, summary='', create_repo=False, owner=None, public=False, dry_run=False, template=None, runner=<function subprocess_runner>)

Scaffold a project at `path` (new or existing), then [`sync()`](#quiresmith.scaffold.sync) it. Idempotent.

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
