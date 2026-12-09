# quiresmith: notes for agents working on this package

Map of the code (each module has a docstring; read it before changing the module):

- `tools.py`: the single list of verbs (`COMMANDS`) and the seam arguments hidden from the CLI (`HIDDEN`). `__main__.py` generates the CLI from it with `cw`. A new verb goes in `COMMANDS`.
- `scaffold.py`: `init` (project-owned files, written once) and `sync` (tool-owned files, regenerated). The template is `data/template/`; `dot-` prefixes become dots.
- `team.py`: ADR 0001. Bases in `data/roles/<role>/{agent.md,core.md}`, overlays in a project's `team/overlays/`, the GENERATED stamp line and hand-edit detection, the ledger.
- `repomap.py`: `map.yaml` to the tables in `AGENTS.md`, and `map --check`.
- `claims.py`: ledger data rules and the commit change rule (ADR 0004).
- `kit.py`: the only module that touches `bindmark`. Imported lazily. bindmark owns the editions format.
- `labels.py`, `check.py`, `install.py`, `lint.py`, `build.py`: one verb each.

Rules:

- `data/skills/` holds only what may live at user level (`quiresmith-setup`): fleet tooling links everything there into the user's Claude homes. Project skills are templates in `data/project_skills/`, rendered into each project; never put them in `data/skills/` (a test enforces it).
- The skill and agent files under `data/` are templates rendered into user projects. They must stay free of anything specific to one project, person or machine: this is a public repository.
- Values (labels, routes, thresholds, requirements) are data in `data/*.yaml`, not constants in code.
- Run `pytest --doctest-modules quiresmith tests`. The bindmark tests skip when bindmark is not importable.
