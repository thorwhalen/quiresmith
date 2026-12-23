# quiresmith.util

Shared helpers: package data, YAML and front matter, file writes, and the runner seam.

Everything here is used by more than one module. The `runner` is the one way the
package reaches external programs (`gh`, `git`): a callable taking an argument
list and returning an object with `returncode`, `stdout` and `stderr`, so a
test or a caller can swap it without patching `subprocess`.

### Module Attributes

| [`DATA`](#quiresmith.util.DATA)   | labels, routes, roles, skills, templates.   |
|---------------------------------------------------------|---------------------------------------------|
| [`Runner`](#quiresmith.util.Runner) | `runner(argv) -> CompletedProcess`-like.    |

### Functions

| [`data_path`](#quiresmith.util.data_path)(\*parts)                       | Path of a file or folder in the package data.                                     |
|-------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------|
| [`read_yaml`](#quiresmith.util.read_yaml)(path[, default])               | Parse a YAML file; `default` when it does not exist or is empty.                  |
| [`dump_yaml`](#quiresmith.util.dump_yaml)(value)                         | YAML text that keeps key order and reads like a person wrote it.                  |
| [`split_front_matter`](#quiresmith.util.split_front_matter)(text)                 | `(front matter, body)` of a Markdown text; `({}, text)` when it has none.         |
| [`join_front_matter`](#quiresmith.util.join_front_matter)(meta, body)            | Inverse of [`split_front_matter()`](#quiresmith.util.split_front_matter). |
| [`sha256_text`](#quiresmith.util.sha256_text)(text)                        | Hex SHA-256 of a text.                                                            |
| [`append_jsonl`](#quiresmith.util.append_jsonl)(path, rows)                 | Append rows to a JSON Lines file (created if missing).                            |
| [`read_jsonl`](#quiresmith.util.read_jsonl)(path)                         | `(line number, parsed row)` for each non-blank line.                              |
| [`rel_posix`](#quiresmith.util.rel_posix)(path, root)                    | `path` relative to `root` in POSIX form, so reports read the same on every OS.    |
| [`subprocess_runner`](#quiresmith.util.subprocess_runner)(argv, \*[, cwd])       | The default runner: run `argv`, capture text output, never raise on status.       |
| [`utc_now`](#quiresmith.util.utc_now)()                                | The current UTC time, to the second, ISO 8601 with a `Z`.                         |
| [`package_version`](#quiresmith.util.package_version)()                        | The installed quiresmith version, or `0+unknown` from a bare checkout.            |
| [`finding`](#quiresmith.util.finding)(level, rule, message, \*\*where) | One check result: `level` is `error`, `warning` or `note`.                        |
| [`report`](#quiresmith.util.report)(findings, \*\*extra)              | A check report: `ok` is false when any finding is an error.                       |

### Exceptions

| [`QuiresmithError`](#quiresmith.util.QuiresmithError)   | An expected failure: what was asked cannot be done.   |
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

Inverse of [`split_front_matter()`](#quiresmith.util.split_front_matter).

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
