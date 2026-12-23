# ADR 0002: Package shape and boundaries: one Python package that renders skills and agents into projects, a separate book kit

*Status: proposed · 2026-12-09 · research: `../research/general/synthesis.md`, an earlier dependency check, and the theme reports on single-sourcing, visual-first design and the editorial workflow*

## Context

The package sets up and runs a research-to-publication project: a repository with a layout, labels, a map for agents and a team of role agents, then the builds that turn the corpus into editions. Three earlier findings bound the design.

- An earlier dependency check concluded: build a new package beside the existing per-essay tool, split the book build kit into its own small package because it has a second consumer, keep dependencies light, treat Pandoc (GPL-2.0) and Quarto as optional subprocesses at most, and ship skills from package data with an install command, with a plugin manifest "later".
- The workflow and specialization reports recommended a Claude Code plugin with a marketplace, and Copier for scaffolding.
- The single-sourcing and visual-first reports recommended Quarto as the default toolchain.

The house rule for boundaries applies: a seam is one keyword argument whose default is a real implementation needing no new dependency, declared only when its replacement already exists somewhere.

## Decision 1: one Python package; skills and agents rendered into each project; a plugin later

| Option | For | Against |
|---|---|---|
| Python package that copies skills into the user's skill folder | Simplest. Matches earlier packages. | Copies have no version and go stale. A user's personal skill outranks a project skill of the same name [1], and the verbs this package needs (`setup`, `capture`, `work`, `publish`, `team`) are common names. |
| Plugin only | Native install, namespacing, a version pin [2][3]. | The deterministic work (rendering agents, linting, building) needs a real program. A plugin with a top-level `bin/` folder is not installed on claude.ai or in Cowork, and a plugin cannot ship a `CLAUDE.md` [3]. |
| Python package plus plugin, one repository, one version | Each part does what it is good at. | Two artifacts to keep at one version. A project-scope plugin still has to be installed by each collaborator, and a cloud session does not load plugins from local settings [2]. |
| **Python package; skills rendered into the project like the agents** | One artifact, one version. The project's skills are tool-owned files in its repository, so every collaborator and every session that opens the repository, cloud sessions included, has the same skills at the version recorded in `.quiresmith.yaml`. The same build-time binding as the agents (ADR 0001). | Skill files are repeated in each project (a few kilobytes). Names need a prefix to avoid personal skills of the same name. The one skill needed before a project exists (`setup`) is installed at user level. |

**Decision: the last option.** `quiresmith sync` renders the project's skills into `.claude/skills/quiresmith-<verb>/` (`capture`, `work`, `publish`, `team`), next to the rendered agents, and records the version. `quiresmith install` puts the one bootstrap skill, `quiresmith-setup`, in the user's skill folder, version-stamped and overwritten on each install. The verifier's write guard is a hook in the verifier's own rendered agent file, which project agents may carry [4]; it needs no plugin (ADR 0004).

This keeps the dependency check's "plugin later". An earlier draft of this record chose "plugin now" for three reasons: the generic verb names need a namespace, the write guard is a hook, and a project can record an enabled plugin in its settings. The second check found a prefix answers the first, an agent-scoped hook answers the second, and committed skill files answer the third more fully than a plugin entry, which each collaborator must still install and which cloud sessions do not load [2]. The plugin stays the named replacement behind the `install=` seam: the format exists, and the move is worth making when a public marketplace audience wants the skills without `pip`, or when the host documents a run-time binding of agents (ADR 0001).

Layout of the repository:

```
pyproject.toml
quiresmith/
  check.py scaffold.py settings.py labels.py repomap.py team.py claims.py lint.py build.py install.py
  kit.py                               the one adapter to the book kit
  __main__.py tools.py                 the command line
  data/
    labels.yaml                        the kinds: label, route, issue form (one list)
    checks.yaml requirements.yaml      thresholds; system requirements
    template/                          the project scaffold
    roles/<role>/agent.md, core.md     the base of each role (ADR 0001)
    skills/quiresmith-setup/           the one user-level skill
    project_skills/quiresmith-{capture,work,publish,team}/   rendered into each project
docs/adr/  docs/research/general/
tests/
```

- Skills call the `quiresmith` command and say how to install it when it is missing.
- Runtime dependencies of the builder: the book kit and a YAML parser. System requirements: `git`, the `gh` command line, and the host. `quiresmith check` reports each with the install command.
- Licence: permissive (MIT or Apache-2.0, fixed at scaffolding). Every runtime dependency is BSD or MIT; GPL tools (Pandoc) are only ever run as separate programs.

## Decision 2: no Copier in v1

Copier's update model (regenerate from the old template, diff, re-apply, with conflicts inline or as reject files [5]) solves a problem this design avoids. Because the shared mechanic lives in the package, a project holds only its own instance and files the package can regenerate. Every file the scaffold writes belongs to one of two classes:

- **Tool-owned**, regenerated from data by `quiresmith sync` and never edited by hand: the map table in `AGENTS.md`, the label set, the issue forms, the rendered agent and skill files, and the package's hook entries in `.claude/settings.json`. An issue form quiresmith did not write (an adopted repository's own `config.yml`), or one edited since, is kept and reported; `sync --force` replaces it. The hashes of the forms it wrote are in `.github/ISSUE_TEMPLATE/.quiresmith-forms.json`.
- **Project-owned** from the moment it is created: chapters, notes, the overlay files, the house style, the path-scoped rule files, `CLAUDE.md` notes.

A file `.quiresmith.yaml` records the answers given at setup and the version that last synced. There is nothing to three-way merge. Copier (MIT) stays the named replacement behind the `template=` seam for the day project-owned files need template updates.

## Decision 3: compose, do not rebuild

| Package | Used for | How | Gap to file there |
|---|---|---|---|
| `penult` [6] | The loop for one article: research, draft, provenance check, images, review, approval | The `publish` skill hands it a Markdown file cut from the corpus | A second seed kind, a Markdown file, behind its existing fetch seam (its design already names this) |
| `article` [7] | A Markdown file to an unpublished draft on a blogging platform, then syndication | Through `penult`, or directly from the publisher seam | None |
| `opsward` | Scoring a project's agent setup | Run by `quiresmith check --deep` when installed | A publication-project template for its generator, so its score knows this layout |
| `coact` | Completing a skill into an agent definition (`coact.emit_agent`) | At package build time, when a new role is authored | The team renderer (base plus overlay) may move there, next to `emit_agent` |
| `skill` | Validating skill files; copy or link installs into other hosts' skill folders | In the package's tests; behind the `install=` seam | None |
| `ge` [8] | Setting the native issue status | Called by the `work` skill when present; otherwise skipped | None |

None is imported by the builder's core. Each is called when present, and the builder works without it.

## Decision 4: the book kit is its own package

`bindmark` turns Markdown and SVG figures into a self-contained HTML document: the edition and cut filters (ADR 0003), chapter assembly, figure checks, the agent edition with its `llms.txt`, and optional PDF. It depends on Python-Markdown (BSD-3-Clause [9]). It is separate because a second in-house tool needs "Markdown to a readable page" without a project around it. The builder depends on it; it knows nothing about the builder.

## Decision 5: the default render toolchain

| Path | Gives | Weight and licence | In v1 |
|---|---|---|---|
| `bindmark` | Self-contained HTML per chapter and per book; the agent edition as Markdown with `llms.txt` and `llms-full.txt` | Pure Python; BSD-3-Clause dependency | **Default** |
| PDF from the same HTML, by WeasyPrint | PDF with the same stylesheet, so one visual system | BSD-3-Clause [10]; needs the Pango system library, and fails on import without it (observed on the development machine) | Optional; used when it imports |
| PDF from the same HTML, by a headless Chromium browser | PDF | A browser already on the machine | Optional fallback |
| Pandoc with a Lua filter, then Typst | PDF, EPUB, DOCX | Pandoc is GPL-2.0 [11] and would only be run as a separate program; Typst is Apache-2.0, 13 to 21 MB [12] | Documented replacement; not built |
| Quarto | Every format, profiles, cross-references | MIT from 1.4, bundling Pandoc, Deno and Typst [13]; 131 to 226 MB per platform [14] | Documented replacement; not built |

Why Quarto is not the default, against two reports that recommend it:

- The two features wanted from it are small over the same block syntax: a block filter by edition (Quarto's is a class on a fenced div chosen by profile [15]) and an `llms.txt` index (documented for Quarto websites; books are not mentioned on that page [16]).
- The kit that becomes `bindmark` already builds an existing project. Switching toolchains would be a rewrite before the first release, for features not yet missed.
- A default should work after `pip install`. A 131 to 226 MB download is a reasonable optional step and a poor first one.

This departs from the earlier dependency check on one point: it named Typst the first-choice PDF backend. The existing kit produces HTML with one stylesheet, so a PDF printed from that HTML keeps a single visual system, while Typst needs a second template that restyles every figure and callout. Typst through Pandoc stays the replacement for typeset quality.

What keeps the door open: the source stays plain Markdown with pandoc fenced divs and pandoc-style citations, so Pandoc and Quarto can read a project without changes to its content [17]. What v1 gives up: EPUB, DOCX, and typeset-quality PDF. A project that needs them installs a backend.

## Seams

| Seam (one keyword argument) | Default | Replacement that exists today |
|---|---|---|
| `render=` (the book kit: `build` and `lint`) | The `bindmark` module: one `bindmark.build` call per edition, `bindmark.lint` for editions, cuts and figures | Pandoc with a Lua filter; Typst; Quarto |
| `runner=` (how GitHub and other programs are reached) | The `gh` command line as a subprocess | `ge`'s functions; a GitHub MCP server; another forge's command line |
| `template=` (the scaffold) | The built-in template folder with standard-library substitution | Copier |
| `install=` (how the user-level skill reaches the host) | A copy into each Claude home, through the `skill` package's `install_bundled` (vendored) | A Claude Code plugin; another host's skills folder |

`publisher=` (where a finished build goes) is a **seam candidate**, not a v1 argument: v1 releases through the `publish` skill (`gh release create`, or `penult` and `article` for articles). It becomes a keyword argument when a second destination is built.

Test hooks are not seams: `which` and `find_module` (in `check`), `roles_dir` and `skills_dir` (in `team`) let tests swap fixtures and are hidden from the command line.

**Not seams:** directory names, label values, the claim-ledger format, the overlay item schema, edition names and block classes, stage names, and lint thresholds. They are data or configuration with one format. External linters (Vale, markdownlint, lychee) are not run by v1; when added they are entries in `checks.yaml`, run when installed. A renderer of agent files for other hosts is not declared as a seam yet, because its replacement does not exist.

## Surfaces

v1 builds two: the rendered skills and agents, and the command line. The Python functions behind the commands take paths and return plain data, so an MCP or HTTP surface would wrap them without a change to the core. Neither is built.

Commands: `check`, `install-skills`, `init`, `sync`, `labels`, `map`, `lint`, `claims`, `team` (`render`, `upgrade`, `check`, `add`, `retire`), `build`.

## Names

Checked on 2026-12-09: all seven candidates are free on PyPI (also in normalized form), on npm, and under the owner's GitHub account.

| Name | For | Verdict | Reason |
|---|---|---|---|
| **quiresmith** | builder | **Recommended** | No repository of that name anywhere on GitHub; a quire is a gathered section of a book, and the maker suffix matches sibling tools. |
| galleys | builder | No | 21 GitHub repositories already use the name. |
| opuskit | builder | No | An existing audio-codec project is called OpusKit. |
| quirebook | builder | No | One namesake, and "book" is too narrow: the package also produces articles. |
| quarry-press | builder | No | The hyphen makes the install name and the import name differ. |
| **bindmark** | book kit | **Recommended** | No namesake; says what it does, binds Markdown. |
| mdleaf | book kit | No | Three GitHub repositories already use the name. |

## Consequences

- One repository, one version, one artifact. A release is a tag and a PyPI upload.
- A user installs with `pip install quiresmith` and `quiresmith install`. A project carries its skills and agents as files, so a collaborator who clones it has them; running `sync` needs the package.
- The first release has no typeset PDF and no EPUB. That is stated in the README.
- Three issues are owed to other packages: the Markdown seed in `penult`, the publication template in `opsward`, and the extraction of the book kit.
- The builder's core imports only the book kit and a YAML parser. Everything else is reached through a seam or called when present.

## How to revisit

- **Plugin:** adopt it behind `install=` when a public audience wants the skills without `pip`, or when the host documents a run-time binding that removes the rendered files (ADR 0001). If a second host needs the skills, add its copy-or-link install behind the same seam.
- **Copier:** if projects start asking for updates to files they own (a new section in the house style template, say), adopt it behind `template=`.
- **Toolchain:** if two projects in a row install a PDF or EPUB backend, or the CSS print output is judged not good enough for a printed book, promote Pandoc with Typst to a built backend. If a project needs cross-references, computed figures and several formats at once, promote Quarto.
- **Book kit split:** if after two releases the second consumer has not adopted `bindmark`, fold it back into the builder.

## REFERENCES

[1] Anthropic. Extend Claude with skills. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills)

[2] Anthropic. Plugins overview. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/plugins](https://code.claude.com/docs/en/plugins)

[3] Anthropic. Plugin manifest reference. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/plugins/manifest-reference](https://code.claude.com/docs/en/plugins/manifest-reference)

[4] Anthropic. Create custom subagents. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/sub-agents](https://code.claude.com/docs/en/sub-agents)

[5] Copier. Updating a project. [copier.readthedocs.io](https://copier.readthedocs.io/en/stable/updating/)

[6] In-house. Design note of penult, the per-essay idea-to-draft loop. 2026-11-06. [github.com/thorwhalen/penult](https://github.com/thorwhalen/penult/blob/main/misc/docs/design.md)

[7] In-house. README of article, the write-once publish-and-syndicate package. [github.com/thorwhalen/article](https://github.com/thorwhalen/article)

[8] In-house. ADR-0001: Native issue statuses carry the live claim; labels keep who and why (ge package). 2026-11-26. [github.com/addaix/ge](https://github.com/addaix/ge/blob/main/docs/decisions/0001-native-issue-statuses.md)

[9] Python-Markdown/markdown. Repository (BSD-3-Clause, licence read from the GitHub API on 2026-12-09). [github.com/Python-Markdown/markdown](https://github.com/Python-Markdown/markdown)

[10] Kozea/WeasyPrint. Repository (BSD-3-Clause, licence read from the GitHub API on 2026-12-09). [github.com/Kozea/WeasyPrint](https://github.com/Kozea/WeasyPrint)

[11] jgm/pandoc. Repository (GPL-2.0, licence read from the GitHub API on 2026-12-09). [github.com/jgm/pandoc](https://github.com/jgm/pandoc)

[12] typst/typst. Repository (Apache-2.0) and release v0.15.1 (asset sizes read from the GitHub API on 2026-12-09). [github.com/typst/typst](https://github.com/typst/typst)

[13] Quarto. License. [quarto.org/license.html](https://quarto.org/license.html)

[14] quarto-dev/quarto-cli. Release v1.11.9 (asset sizes read from the GitHub API on 2026-12-09). [github.com/quarto-dev/quarto-cli](https://github.com/quarto-dev/quarto-cli/releases/tag/v1.11.9)

[15] Quarto. Project profiles. [quarto.org](https://quarto.org/docs/projects/profiles.html)

[16] Quarto. Output for LLMs (llms-txt). [quarto.org](https://quarto.org/docs/websites/website-llms.html)

[17] Pandoc. Lua filters. [pandoc.org/lua-filters.html](https://pandoc.org/lua-filters.html)
