# quiresmith

Set up and run a research-to-publication project (a book, a long report, a series of articles) as a GitHub repository worked by AI agents.

```bash
pip install quiresmith
quiresmith install-skills                 # the bootstrap skill, at user level
quiresmith init tidal-pools --title "A Field Guide to Tidal Pools"
quiresmith labels tidal-pools --dry-run   # then without --dry-run
```

You get a repository laid out for the work (`chapters/ notes/ sources/ claims/ figures/ research/ team/`), a label per kind of work, an `AGENTS.md` map agents can trust, and a team of role agents and skills rendered into the project’s own `.claude/` folder, so every collaborator and every session that opens the repository has them.

Or just tell Claude Code “I want to write a book about tide pools”: the `quiresmith-setup` skill runs the commands above.

## What is in a project

| Piece                         | What it is                                                                                                                               | Who writes it                                               |
|-------------------------------|------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------|
| `map.yaml`                    | What each folder holds, which kinds of issue touch it, which roles write there                                                           | The project                                                 |
| `AGENTS.md`                   | The entry point for agents; its map tables are generated from `map.yaml`                                                                 | The project, except between the markers                     |
| Labels                        | `idea research verify structure draft figure publish tooling needs-human blocked`: the kind of work. Progress is the native issue status | Data, applied with `gh`                                     |
| `.claude/agents/`             | `researcher`, `editor`, `verifier`, `figure-maker`, rendered from a base plus the project’s overlay                                      | `quiresmith team render` only                               |
| `.claude/skills/quiresmith-*` | `capture`, `work`, `publish`, `team`                                                                                                     | `quiresmith team render` only                               |
| `team/overlays/<role>.yaml`   | The project’s itemized changes to a role, each with a reason and an origin                                                               | The project, one item at a time                             |
| `team/ledger.jsonl`           | Append-only record of every change to the team                                                                                           | quiresmith                                                  |
| `claims/<file>.jsonl`         | One row per factual claim, with quote selectors into the text and its sources                                                            | Writers add `unchecked` rows; only the verifier checks them |
| `editions.yaml`               | What the human and agent editions do with `detail`, `agent-only`, `human-only` blocks                                                    | The project                                                 |

## Commands

| Command                                                           | Does                                                                                                                                                                                                                                   |
|-------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `quiresmith check`                                                | Is this machine ready? Each missing piece comes with its install command                                                                                                                                                               |
| `quiresmith init [PATH]`                                          | Lay out a new project, or adopt an existing folder: never moves or overwrites a file. `--create-repo` also runs `gh repo create --private`                                                                                             |
| `quiresmith sync [PATH]`                                          | Regenerate every tool-owned file (map tables, issue forms, agents, skills, the verifier’s guard); an issue form, agent, skill or hook file it did not write, or one edited since, is kept and reported (`--force` replaces them all)   |
| `quiresmith labels [PATH]`                                        | Create or update the labels (`gh label create --force`); `--dry-run` prints the commands                                                                                                                                               |
| `quiresmith map [PATH]`                                           | Write the map tables into `AGENTS.md`; `--check` compares map, folders and file                                                                                                                                                        |
| `quiresmith team render` / `upgrade` / `check` / `add` / `retire` | Render the team (a role pinned to an older version is reported `behind` and kept); move it to the installed base; report hand edits and broken anchors; add or retire one overlay item                                                 |
| `quiresmith claims check`                                         | The claim ledger’s rules; `--commit REV` checks a commit against the change rule                                                                                                                                                       |
| `quiresmith lint`                                                 | Chapter order, notes (ids, links, orphans, citations; code is skipped), claims, and editions, figures and in-page anchors through the book kit, with its statistics per chapter (visible words, figures, longest run without a visual) |
| `quiresmith build`                                                | `--edition human|agent`, `--cut full|public`, rendered by the book kit [bindmark](https://github.com/thorwhalen/bindmark)                                                                                                              |
| `quiresmith install-skills`                                       | Put the `quiresmith-setup` skill in your Claude Code home                                                                                                                                                                              |

Every command prints JSON and exits non-zero when its report is not ok.

## Specializing the agents

Each role ships as a base (front matter and a procedure). A project specializes it with items in `team/overlays/<role>.yaml`: `add` a line, `override` or `remove` an anchored passage. `quiresmith team render` writes base plus overlay into `.claude/agents/<role>.md` with a hash line, so a hand edit is detected and never overwritten without `--force`. Changes that widen what a role can do (tools, MCP servers, permissions, hooks, memory) are applied only when they carry `approved_by`.

```bash
quiresmith team add editor "Spell out a unit on its first use in each chapter." \
  --reason "two reviews flagged unexplained units" --origin "issue 41"
quiresmith team render
```

## The verifier

Only the verifier may mark a claim checked, and it may not check a claim it wrote. Three layers keep it honest: the ledger’s data rules (`claims check`), a change rule on commits (a commit that marks claims checked must carry `Checked-by: verifier` and may touch only `claims/`; the verifier has no shell, so the session that called it makes that commit), and a `PreToolUse` hook in the verifier’s own agent file that refuses writes outside `claims/` (the project’s, or the same folder in another git worktree of it). A public build is refused while any of its claims is `unsupported`.

## Requirements

Python 3.10+, `git`, the GitHub command line `gh` (logged in), and the book kit `bindmark` (installed with quiresmith). Optional: `mmdc` (Mermaid to SVG). `quiresmith check` says what is missing and how to get it.

## Design

The decisions and the research behind them are in [`docs/adr/`](docs/adr) and [`docs/research/general/`](docs/research/general). What is deliberately not in this release, and the gaps filed for neighbouring tools, is in [`docs/next.md`](docs/next.md).

Seams (one keyword argument each, a working default, a named replacement): `render=` (the book kit for `build` and `lint`: bindmark; Pandoc, Typst or Quarto), `runner=` (the `gh` command line; a GitHub MCP server), `template=` (the built-in template folder; Copier), `install=` (a copy into each Claude home; a Claude Code plugin). v1 has no typeset PDF and no EPUB.

Settings: a project’s `.quiresmith.yaml` may hold `checks:` (laid key by key over the package’s thresholds; its `figures:` section goes to bindmark’s figure lint), `labels:` (merged by name with the package’s label list, which is also the routing table and the issue forms), and two keys for the build:

```yaml
chapters: [preface.md, ch1-tides.md, ch2-pools.md]   # reading order; optional
theme: theme.yaml        # bindmark tokens file (light, dark, fonts, css); optional
```

Without `chapters:`, chapters are read in the book kit’s order: a numeric front-matter `order` first, then natural name order (`ch2` before `ch10`). With it, the listed files come first and any other chapter follows, with a lint warning. The theme’s `css` extends bindmark’s default stylesheet (`replace_css: true` replaces it); `lint` uses the theme’s colours for the figure colour check.
