# quiresmith.repomap

`quiresmith map`: `map.yaml` is the single source; `AGENTS.md` shows it.

The map lists each top-level area (what it holds, the kinds of issue that touch it,
the roles that write there, its rule file). [`write_map()`](#quiresmith.repomap.write_map) renders two tables into
`AGENTS.md` between two markers, leaving everything outside them to the project:
“where things go” from the areas, and “who does what” from the routes carried by the
label list ([`quiresmith.settings.label_set()`](quiresmith.settings.html.md#quiresmith.settings.label_set), the one list of kinds).
[`check_map()`](#quiresmith.repomap.check_map) compares the map with the folders, the labels and the file.

### Functions

| [`load_map`](#quiresmith.repomap.load_map)(project)                      | The project's `map.yaml`, validated.                                                  |
|-----------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------|
| [`render_tables`](#quiresmith.repomap.render_tables)(map_data[, routes])      | The Markdown that goes between the markers; `routes` default to the package's labels. |
| [`write_map`](#quiresmith.repomap.write_map)([project, target])           | Regenerate the map region of `target`.                                                |
| [`check_map`](#quiresmith.repomap.check_map)([project, target, settings]) | Compare the map with the folders and with `target`; return a report.                  |
| [`validate_map`](#quiresmith.repomap.validate_map)(data)                     | Problems with a map against `data/map.schema.json` (the subset it uses).              |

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
