# For AI agents

`quiresmith` ships artifacts for coding agents alongside its code. This page lists
them, says where each lives in the repository, and points at the
machine-readable copies of this documentation.

## Skills

Skills are folders holding a `SKILL.md` (the [Agent Skills](https://agentskills.io) format): a description that tells an agent when to use it and a body with the procedure. Install one into your agent with `gh skill` (any host: `--agent claude-code`, `copilot`, `cursor`, `codex`, `gemini`), or use the copy bundled in the wheel.

### `quiresmith-setup`

Set up a research-to-publication project (a book, a long report, a series of articles) as a GitHub repository run by agents. Use when someone says “I want to write X”, “start a book project”, “set up a writing project”, “new research project”, “make this folder a quiresmith project”, or wants an existing manuscript folder adopted with labels, a map for agents and a team of role agents. Interviews briefly, then runs quiresmith check, init, labels and team render.

```bash
gh skill install thorwhalen/quiresmith quiresmith-setup --agent claude-code
```

Source: [`quiresmith/data/skills/quiresmith-setup`](https://github.com/thorwhalen/quiresmith/tree/HEAD/quiresmith/data/skills/quiresmith-setup) (bundled with the pip package).

The bundled skills are also on disk after `pip install quiresmith`, under the package’s `data/skills/` directory; link them into an agent without network access with `skill link-skills <that directory>`.

## Instruction files

Files agents read before working in this repository.

- [`CLAUDE.md`](https://github.com/thorwhalen/quiresmith/tree/HEAD/CLAUDE.md): read by Claude Code

## Machine-readable documentation

This site publishes the same documentation in forms that fit an agent’s context window:

- [`llms.txt`](https://thorwhalen.github.io/quiresmith/llms.txt): an index of every page with a one-line description ([llms.txt](https://llmstxt.org) format)
- [`quiresmith.md`](https://thorwhalen.github.io/quiresmith/quiresmith.md): the whole documentation as one Markdown file
- `<page>.html.md`: a rendered Markdown twin of every page, advertised from each page’s `<head>` with `<link rel="alternate" type="text/markdown">`
- [`objects.inv`](https://thorwhalen.github.io/quiresmith/objects.inv): the Sphinx inventory: a symbol-to-URL index (`sphobjinv convert plain objects.inv -`)
