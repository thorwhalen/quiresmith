# quiresmith: notes for agents working on this package

Map of the code (each module has a docstring; read it before changing the module):

- `tools.py`: the single list of verbs (`COMMANDS`) and the arguments hidden from the CLI (`HIDDEN`: seams, `settings`, test hooks). `__main__.py` generates the CLI from it with `cw`. A new verb goes in `COMMANDS`.
- `scaffold.py`: `init` (project-owned files, written once) and `sync` (tool-owned files, regenerated). The template is `data/template/`; `dot-` prefixes become dots.
- `settings.py`: the one settings loader. `load_settings` lays a project's `checks:` over `data/checks.yaml`; `label_set` merges a project's `labels:` by name with `data/labels.yaml`, the one list of kinds (label, route, issue form). Every check takes `settings=`.
- `team.py`: ADR 0001. Bases in `data/roles/<role>/{agent.md,core.md}`, overlays in a project's `team/overlays/`, the GENERATED stamp line and hand-edit detection, the ledger. `render` never moves a pinned `base_version` (reports `behind`); `upgrade` does.
- `repomap.py`: `map.yaml` to the tables in `AGENTS.md`, and `map --check`.
- `claims.py`: ledger data rules and the commit change rule (ADR 0004).
- `seeding.py`: `claims seed`, unchecked rows from a manuscript's numbered citations; only adds.
- `kit.py`: the only module that touches `bindmark` (public names only, pinned `<0.1`). One `bindmark.build` call per edition, `bindmark.lint` findings and per-chapter stats mapped to quiresmith's shape, `chapter_order` (bindmark's reading order). bindmark owns the editions format, the cut checks, the default chapter order and the output layout; quiresmith adds the project's `chapters:` list and `theme:` (`lint.chapter_plan`, `settings.theme_path`).
- `_bundled.py`: vendored copy of the `skill` package's `install_bundled` (MIT), used by `install.py`.
- `labels.py`, `check.py`, `install.py`, `lint.py`, `build.py`: one verb each.

Rules:

- `data/skills/` holds only what may live at user level (`quiresmith-setup`): fleet tooling links everything there into the user's Claude homes. Project skills are templates in `data/project_skills/`, rendered into each project; never put them in `data/skills/` (a test enforces it).
- The skill and agent files under `data/` are templates rendered into user projects. They must stay free of anything specific to one project, person or machine: this is a public repository.
- Values (labels with their routes and forms, thresholds, requirements) are data in `data/*.yaml`, not constants in code.
- Run `pytest` (doctests included).
