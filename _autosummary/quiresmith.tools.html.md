# quiresmith.tools

The verbs quiresmith offers, as plain functions: the single list every surface is made from.

The command line (`quiresmith.__main__`) is generated from [`COMMANDS`](#quiresmith.tools.COMMANDS); an
MCP or HTTP surface would wrap the same functions. Each takes a project path first
and returns plain data (dicts and lists), so a surface only has to print or serialize.
Seam arguments (`runner`, `render`, `kit`, …) are for Python callers and
are hidden from the command line.

### Module Attributes

| [`COMMANDS`](#quiresmith.tools.COMMANDS)   | The command tree.                                                                                                                                 |
|-------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------|
| [`HIDDEN`](#quiresmith.tools.HIDDEN)     | the seams (`render`, `runner`, `template`, `install`), the merged `settings`, and test hooks (`which`, `find_module`, `roles_dir`, `skills_dir`). |

### Functions

| [`map_`](#quiresmith.tools.map_)([path, check])                                | Write the map tables into AGENTS.md from map.yaml; with --check, only compare.            |
|-----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| [`team_render`](#quiresmith.tools.team_render)([path, role, force])                   | Render role agents and project skills from the package bases and team/overlays/.          |
| [`team_upgrade`](#quiresmith.tools.team_upgrade)([path, role, force])                  | Render roles and skills from the installed base and move their pinned versions.           |
| [`team_check`](#quiresmith.tools.team_check)([path])                                 | Report hand-edited generated files, overlay problems and roles behind the installed base. |
| [`team_add`](#quiresmith.tools.team_add)(role[, text, path, kind, heading, ...])   | Add one overlay item to ROLE (kind add|override|remove), with its reason and origin.      |
| [`team_retire`](#quiresmith.tools.team_retire)(role, item_id, \*[, path, reason, by]) | Retire one overlay item of ROLE.                                                          |
| [`claims_check`](#quiresmith.tools.claims_check)([path, commit])                       | Check the claim ledgers' data rules; with --commit REV, check that commit's change rule.  |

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
