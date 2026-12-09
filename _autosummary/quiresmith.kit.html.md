# quiresmith.kit

The one place quiresmith talks to the book kit, `bindmark`.

`build` and the edition, cut and figure parts of `lint` are bindmark’s work
(ADR 0002, decision 4). quiresmith finds the project’s chapters, title, summary,
`editions.yaml`, theme and figure thresholds, and makes one call. Which chapters a cut
holds, the private-file skip, the fail-closed checks before any write, the remnant
scan and the output layout (`build/<cut>/human/`, `build/<cut>/agent/`) are all
bindmark’s, and so is the default reading order of a folder of chapters
([`chapter_order()`](#quiresmith.kit.chapter_order): front-matter `order`, then natural name order).

The `render=` seam of `quiresmith.build.build()` and `quiresmith.lint.lint()`
is any object with bindmark’s `build` and `lint` functions; its default is the
`bindmark` module. Pandoc with Typst, or Quarto, would replace it.

### Module Attributes

| [`DEFAULT_RENDER`](#quiresmith.kit.DEFAULT_RENDER)   | bindmark: bind Markdown chapters and SVG figures into a book.               |
|-------------------------------------------------------------------|-----------------------------------------------------------------------------|
| [`EDITION_OUTPUTS`](#quiresmith.kit.EDITION_OUTPUTS)  | Which of bindmark's outputs make each edition; `None` asks for all of them. |

### Functions

| [`default_editions_text`](#quiresmith.kit.default_editions_text)()                          | The editions file a new project starts from: bindmark's own (bindmark owns the format).   |
|---------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| [`chapter_order`](#quiresmith.kit.chapter_order)(folder)                            | The chapter files of `folder` in bindmark's reading order; empty when there are none.     |
| [`build_outputs`](#quiresmith.kit.build_outputs)(chapters, \*, out_dir, cut, ...)   | One `render.build` call for an edition (or all outputs); paths returned as strings.       |
| [`lint_kit`](#quiresmith.kit.lint_kit)(chapters, \*, project[, editions, ...]) | Edition, cut and figure checks of the chapters, from `render.lint`.                       |
| [`as_finding`](#quiresmith.kit.as_finding)(f)                                    | A bindmark finding (code, severity, path, line, message, section) in quiresmith's shape.  |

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
