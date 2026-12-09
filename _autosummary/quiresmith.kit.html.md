# quiresmith.kit

The one place quiresmith talks to the book kit, `bindmark`.

`build` and the edition, cut and figure parts of `lint` are bindmark’s work
(ADR 0002, decision 4). quiresmith finds the project’s chapters, title, summary,
`editions.yaml` and figure thresholds, and makes one call. Which chapters a cut
holds, the private-file skip, the fail-closed checks before any write, the remnant
scan and the output layout (`build/<cut>/human/`, `build/<cut>/agent/`) are all
bindmark’s.

The `render=` seam of `quiresmith.build.build()` and `quiresmith.lint.lint()`
is any object with bindmark’s `build` and `lint` functions; its default is the
`bindmark` module. Pandoc with Typst, or Quarto, would replace it.

### Module Attributes

| [`DEFAULT_RENDER`](#quiresmith.kit.DEFAULT_RENDER)   | bindmark: bind Markdown chapters and SVG figures into a book.               |
|-------------------------------------------------------------------|-----------------------------------------------------------------------------|
| [`EDITION_OUTPUTS`](#quiresmith.kit.EDITION_OUTPUTS)  | Which of bindmark's outputs make each edition; `None` asks for all of them. |

### Functions

| [`default_editions_text`](#quiresmith.kit.default_editions_text)()                        | The editions file a new project starts from: bindmark's own (bindmark owns the format).   |
|-------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| [`build_outputs`](#quiresmith.kit.build_outputs)(chapters, \*, out_dir, cut, ...) | One `render.build` call for an edition (or all outputs); paths returned as strings.       |
| [`lint_findings`](#quiresmith.kit.lint_findings)(chapters, \*, project[, ...])    | Edition, cut and figure findings for the chapters, from `render.lint`.                    |
| [`as_finding`](#quiresmith.kit.as_finding)(f)                                  | A bindmark finding (code, severity, path, line, message, section) in quiresmith's shape.  |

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

### quiresmith.kit.build_outputs(chapters, \*, out_dir, cut, edition, title, summary='', editions=None, render=<module 'bindmark' from '/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/bindmark/_\_init_\_.py'>)

One `render.build` call for an edition (or all outputs); paths returned as strings.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.kit.default_editions_text()

The editions file a new project starts from: bindmark’s own (bindmark owns the format).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### quiresmith.kit.lint_findings(chapters, \*, project, editions=None, thresholds=None, render=<module 'bindmark' from '/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/bindmark/_\_init_\_.py'>)

Edition, cut and figure findings for the chapters, from `render.lint`.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)]
