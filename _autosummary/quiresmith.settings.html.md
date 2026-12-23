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
  project root ([`theme_path()`](#quiresmith.settings.theme_path)).

Every check takes the merged result through one `settings` argument, so a caller
can also hand one in directly.

### Module Attributes

| [`CONFIG_FILE`](#quiresmith.settings.CONFIG_FILE)   | The project's own settings file, at its root.   |
|----------------------------------------------------------------|-------------------------------------------------|

### Functions

| [`project_config`](#quiresmith.settings.project_config)(project)       | The project's `.quiresmith.yaml` as a mapping (empty when there is none).            |
|--------------------------------------------------------------------------------|--------------------------------------------------------------------------------------|
| [`load_settings`](#quiresmith.settings.load_settings)([project])      | The check settings: `data/checks.yaml` with the project's `checks:` over it.         |
| [`label_set`](#quiresmith.settings.label_set)([project])          | The kinds of work: the package's labels merged by name with the project's `labels:`. |
| [`routes`](#quiresmith.settings.routes)([project, labels])     | `{kind: {to, then}}` for every label that carries a route.                           |
| [`merge`](#quiresmith.settings.merge)(base, over)             | `over` laid over `base`: mappings merge key by key, anything else is replaced.       |
| [`theme_path`](#quiresmith.settings.theme_path)(project[, config]) | The project's `theme:` file (relative to the project root), or `None` when unset.    |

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

Raises [`QuiresmithError`](quiresmith.util.html.md#quiresmith.util.QuiresmithError) when the file is named but missing.

* **Return type:**
  [`Path`](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [`None`](https://docs.python.org/3/builtins/constants.html#None)
