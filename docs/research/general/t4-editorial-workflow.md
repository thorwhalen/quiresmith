# GitHub as the editorial workflow for agent-run research-to-publication projects, and prior art for the tooling

*2026-12-09. Scope: GitHub issues/labels/Projects as an editorial board, PR review of prose, linting and link checking, verification, repo maps for agents, prior-art authoring stacks and AI writing agents, and how Claude Code packages agent primitives. Requested for: the publishing-project package.*

## Summary and recommendation

1. Package the whole thing as **one Claude Code plugin plus a one-file marketplace** in a GitHub repo. A plugin holds skills, subagents, hooks, MCP servers, a `bin/` folder and monitors, loads as one unit, and is installed with `claude plugin marketplace add <owner>/<repo>` then `claude plugin install <name>@<marketplace>` [1][2][3]. A private marketplace works with whatever git credentials the machine already has [4].
2. **A plugin cannot ship a CLAUDE.md**: Claude Code does not load one at the plugin root, and `claude plugin validate` warns about it [3]. So the repo map, labels and project rules must be **written into the new project by the setup agent** (the plugin's `setup` skill plus a template), not delivered by the plugin. Use a template engine for that step: Copier gives `copier update` from a git-tagged template, which keeps a living project in step with the "mechanic" while the project's own files stay the "instance" [5].
3. **Use two layers of map**: `AGENTS.md` or `CLAUDE.md` at the root (short, under about 200 lines [6]) plus nested `CLAUDE.md` or `.claude/rules/*.md` with `paths:` globs per directory, which load only when an agent touches matching files [6][7]. Claude Code reads `AGENTS.md` only when no `CLAUDE.md` exists, so the setup agent should write `CLAUDE.md` that imports `AGENTS.md` [6]. Add `llms.txt` only for the published agent-readable output, not as the internal map [8].
4. **Labels carry who and why; native issue statuses carry live state** (the in-house ADR on this holds up). Labels: stage (`idea`, `research`, `verify`, `structure`, `tooling`, `draft`, `copyedit`, `proof`, `publish`) and role (one label per agent). Create them from issue forms with auto-applied labels [9] and a Projects board with a single-select Stage field and views [10]. Use `CODEOWNERS` plus "require review from code owners" to route chapters to a human owner [11].
5. **Prose review runs as PR checks plus suggested changes**: Vale for house style (rule files in YAML, MIT) [12], markdownlint for structure [13], lychee for links (Markdown-aware, Apache-2.0/MIT, has an Action) [14]. Agents propose edits as suggested changes, which a human commits in batches and which are attributed with co-authorship [15].
6. **Verification is the weakest link and the package should build it, not borrow it.** Published audits of deep-research systems report citation accuracy of 40-80% and URL hallucination rates of 3-13% [16][17]; STORM's own authors list source-bias transfer and over-association of unrelated facts [18]. Newsroom practice supplies the pattern: per-piece checklist, every statement of fact checked or scope agreed, verified / false / unverifiable ratings [19]. Build a claim ledger in the repo (one line per claim: location, source, status) and a verifier agent that is not the drafting agent.
7. **Manubot and Quarto are the closest structural prior art** (Markdown source, CI builds HTML and PDF, PR-time checks) [20][21]. Adopt the pattern, not the tool, unless the book's build needs their citation or notebook features.

## Sub-theme 1. Editorial stages mapped to GitHub objects and agent roles

The stage list below is mine (an estimate of a sensible mapping), drawn from the publishing stages named in the brief and the newsroom sources [19]; no single authoritative standard exists, and the newsroom search found none [19].

| Publishing stage | GitHub object | Label / state | Agent role | Output | Verdict |
|---|---|---|---|---|---|
| Acquisition (is this worth writing) | Issue from `idea` form | `stage:idea` | scout / researcher | one-paragraph brief | adapt |
| Research | Issue + notes files | `stage:research` | researcher | annotated sources, claims list | adapt |
| Developmental edit (structure) | PR touching outline | `stage:structure` | structural editor | revised outline, move list | adapt |
| Drafting | PR per chapter | `stage:draft` | writer | chapter Markdown | adapt |
| Fact-check | Issue per chapter, claim ledger | `stage:verify` | verifier | ledger rows rated verified / false / unverifiable | adapt |
| Copyedit | PR review, suggested changes | `stage:copyedit` | copyeditor | suggestions, Vale clean | adapt |
| Proofread | CI plus final read | `stage:proof` | proofreader | zero lint, zero dead links | adapt |
| Production | Release workflow | `stage:publish` | publisher | PDF, HTML, agent Markdown | adapt |

Tool facts. GitHub Projects supports custom single-select fields, table/board/roadmap views and built-in automations, and syncs two-way with issues [10]. Milestones and labels are plain metadata there [10]. Issue forms are YAML in `.github/ISSUE_TEMPLATE/`, accept `labels:` to auto-apply them, and a `config.yml` can disable blank issues [9]; issue forms are in public preview [9], so the setup agent should also be able to create labels with `gh`. An in-house design for a per-essay loop driven by issues already exists and uses the same shape; the new package should extend it rather than reinvent it. Native issue statuses (Backlog, Todo, In progress, In review, Done) are an in-house finding, relied on here, not re-verified.

## Sub-theme 2. PR-based review of prose

| Mechanism | What it gives | Limit | Verdict |
|---|---|---|---|
| Suggested changes | Reviewer proposes exact edits; one-click commit or batch; suggester is co-author [15] | needs write access; fork PRs need maintainer-edit permission [15] | adopt |
| `CODEOWNERS` | Auto-requests reviewers per path; with branch protection it blocks merge without owner approval; file under 3 MB; per-branch [11] | owners must have write access; draft PRs do not request reviewers [11] | adopt (map `book/ch-*/` to a human or team) |
| Review per chapter PR | Small diffs, one verifier pass | needs discipline on PR size | adopt |
| Agent-authored suggestions through `gh api` | Same flow, machine proposer | not verified here; a reviewer-agent API path should be tested early | study |

## Sub-theme 3. Linting and link checking

| Tool | Does | Facts | Verdict |
|---|---|---|---|
| Vale | Prose style linter, YAML rules (`extends: substitution`, severity `level`), structure-aware (skips code), Go binary, `vale-action` for CI, MIT [12] | it is a rule framework, not a grammar checker [12]; the `.vale.ini` format was not read | adopt (house vocabulary, banned phrases) |
| markdownlint | Markdown structure rules, config by JSON, inline disable comments, MIT [13] | structural only | adopt |
| textlint | Pluggable, no default rules, `--fix`, Markdown out of the box, MIT [22] | overlaps Vale | study (only if Vale lacks a needed rule) |
| lychee | Async link checker for Markdown/HTML/CSS/XML, cache file, `lychee-action`, Apache-2.0/MIT [14] | anchors and mail opt-in [14]; PDF needs preprocessing [14] | adopt (also catches fabricated URLs, see [16]) |
| alex, write-good | Insensitive-language and weak-phrase linters | not read in this run; no source cited | study |

## Sub-theme 4. Fact-checking and claim registries

Newsroom practice [19]: the reporter hands over the draft with sources and notes; scope is either every statement of fact or an agreed set of sections; each story has its own checklist with numbers checked first; editors are the last check; checks must sit inside the workflow because skipped checks under pressure are the main failure (vendor opinion, so treat as weak evidence) [19]. A Claude skill with a verified / false / unverifiable rating template exists [19]; it is a starting point to read, not evidence of quality.

Machine evidence of why this matters: URL-level hallucination of about 3-13% and non-resolving URLs of 5-18% in deep-research agents, with an open tool (`urlhealth`) that reduced them [16]; citation accuracy of 40-80% across systems and many statements unsupported by their own sources [17]; errors that arise in planning and compound, so per-step audit is proposed [23]; statements that drift from the cited source and invented references [24]. All are preprints [16]-[24], rates vary by what was measured, and the exact methods were not read in full.

| Design element | Recommendation | Verdict |
|---|---|---|
| Claim ledger file (`claims.jsonl` or table: id, chapter, span, source id, quote, status, checked-by) | one row per factual claim, spans as anchored selectors (see in-house annotation survey) | adopt |
| Separate verifier agent with read-only tools, no drafting rights | independence from the writer | adopt |
| Mandatory link and quote check before `stage:proof` | lychee plus quote-in-source check | adopt |
| Ratings | verified / false / unverifiable [19] plus "source-says-otherwise" | adapt |

## Sub-theme 5. Repo maps and routing agents

| Mechanism | Facts | Verdict |
|---|---|---|
| `CLAUDE.md` hierarchy | Loaded at launch from the working directory upward; subdirectory files load on demand when Claude reads or edits a file there; target under 200 lines; `@path` imports up to four hops but they do not reduce context cost [6] | adopt |
| `.claude/rules/*.md` with `paths:` | Rules loaded only when matching files are touched; discovered recursively [6] | adopt (one rule file per content area: book, figures, research) |
| `AGENTS.md` | Open "README for agents", nearest file wins in monorepos, supported by many tools, stewarded by the Agentic AI Foundation [25]; Claude Code reads it only if no `CLAUDE.md` is present [6] | adopt via import from `CLAUDE.md` |
| `llms.txt` | Proposal (v2.1, 2024), H1 + blockquote + H2 link lists, Markdown mirrors of pages [8] | adapt for the published agent-readable edition, not the repo map |
| Directory READMEs / `MAP.md` | Not sourced; a generated structural map (tree with one-line purpose per directory) is my recommendation, kept honest by a check that fails when a directory lacks an entry | adapt (estimate) |
| Skill `paths:` field | Skills can activate on file globs; nested `.claude/skills/` load when a file there is read [26] | adopt |
| Routing by label | Subagents are chosen by their `description`; a project can set a default agent in `.claude/settings.json` [27]. Label-to-agent routing needs a thin dispatcher (a skill or workflow) reading the issue label; no native mechanism was found | adapt |
| "Talk to the repository" | Claude Code in the repo is already that interface; a root `CLAUDE.md` that says "you are the project editor; delegate by label" plus the map is the design. External repo digesters (Gitingest, Repomix) pack a repo into one LLM-friendly file with tree and token count [28]; DeepWiki's Q&A features could not be confirmed in this run | adapt (use Claude Code itself; digesters only for sharing outside) |

## Sub-theme 6. Authoring and publishing stacks (prior art)

| Tool | What it is | Relevance | Verdict |
|---|---|---|---|
| Manubot (rootstock) | Template repo, Markdown in `content/`, CI on each PR to catch errors such as invalid citations, build to HTML and PDF on `main`, hosted on GitHub Pages [20] | nearest analogue of "repo as manuscript with CI" | study, borrow the CI shape |
| Quarto manuscripts | `.qmd` or notebooks to a website plus PDF/Word/LaTeX, Quarto 1.4+ [21] | multi-format single-source, but aimed at computational papers | adapt (candidate build engine) |
| MyST / mystmd, Jupyter Book 2 | MyST document engine, MIT, started at Curvenote, now with the Jupyter Book team; Jupyter Book 2 is a MyST distribution [29] | strong Markdown-with-roles syntax for figures, cross-references, citations | study |
| Curvenote | Open-source tools and services around MyST, collaborative editor exporting MyST [29] | publishing services; not required | avoid for v1 |
| Leanpub | Writes in Markua or Leanpub-flavoured Markdown from Dropbox or GitHub; one source to PDF, EPUB, MOBI, HTML [30] | distribution channel for a finished book, not a workflow | study |
| O'Reilly Atlas | Git-based, builds PDF/EPUB/MOBI/HTML, CSS styling, EPUBCheck option [31] | proves the pattern at scale; source markup not confirmed here | study |
| Bookdown, Distill, PubPub, Overleaf with git | not verified in this run (a fetch was redirected for Bookdown and refused for PubPub; Distill and Overleaf were not searched) | no claim made | unverified |
| Copier | Renders project templates from git or local paths, questionnaire in `copier.yml`; `copier update` re-applies template changes using `.copier-answers.yml` and git tags (PEP 440), conflicts written inline [5][32] | the setup step and the later "mechanic update" | adopt |
| Cookiecutter, GitHub template repos | not read in this run | GitHub template repos copy once with no update path (my inference from how they work, not a cited claim) | study |
| In-house write-once publisher | existing package that publishes Markdown to Substack and syndicates | the publisher agent should call it rather than reimplement | adopt |

## Sub-theme 7. AI research and writing agents: what they get right and wrong

| System | Right | Wrong or unverified | Verdict |
|---|---|---|---|
| STORM | Splits pre-writing from writing; perspective-guided questions to a source-grounded expert; outline first; 25 points more articles judged organized and 10 more broad versus an outline-driven RAG baseline [18] | source bias transfer, over-association of unrelated facts [18]; tuned to Wikipedia-style articles | adapt the perspective-question stage for the researcher agent |
| Co-STORM | Human can observe and steer a multi-agent discussion; a tree-shaped mind map organizes findings; 20-person study [33] | small study [33] | study (the mind map is a candidate structure view) |
| GPT-Researcher | Planner, parallel execution agents, publisher; Apache-2.0; reports of 2,000+ words from 20+ sources; about $0.08 standard and about $1.30 deep per run (project's own figures) [34] | authors say it is experimental and not for academic use; their relevance benchmark is their own, on 28 tasks [34] | study |
| AI Scientist | End-to-end loop including simulated reviewer; under $15 per paper (claimed) [35] | quality judged by an automated reviewer, not humans; abstract reports no failure modes [35] | avoid as a model for trust |
| OpenAI and Gemini deep research | not read in this run (no vendor page fetched) | the audits above include them [16][17] | unverified; treat output as unverified drafts |

Common lesson: the strong parts are decomposition (plan, retrieve per question, aggregate) and outline-first; the weak part is the link between a sentence and its source. This supports a verifier stage independent of the drafter.

## Sub-theme 8. How Claude Code primitives are packaged (current docs, read 2026-12-09)

| Primitive | Where it lives | Key facts | Fit for the package |
|---|---|---|---|
| Plugin | directory with `.claude-plugin/plugin.json` (only `name` required), `skills/`, `agents/`, `commands/`, `hooks/hooks.json`, `.mcp.json`, `bin/`, `monitors/` [3] | skills are namespaced `/plugin:skill`; agents `plugin:name`; `${CLAUDE_PLUGIN_ROOT}` for files, `${CLAUDE_PLUGIN_DATA}` survives updates; no root CLAUDE.md [3] | the delivery unit |
| Marketplace | repo with `.claude-plugin/marketplace.json` (`name`, `owner`, `plugins[]` with `name`, `source`) [2] | sources: relative path, `github`, `git-subdir`, `url`, `archive`, `npm`; `claude plugin validate` checks it; pin with `ref`/`sha` [2][4] | one repo can be both marketplace and plugin |
| Install scope | user, project (committed `.claude/settings.json`, each collaborator still installs), local [1] | `claude plugin marketplace add <repo> --scope project` writes the shared setting [4] | the setup agent should add project scope so every agent session has the team |
| Versioning | bump `version` per release or omit it to track commits; setting it in both manifest and entry is flagged [4] | cached copy updates only when the computed version changes [4] | omit `version` while iterating |
| Subagent | `agents/*.md`, frontmatter `name`, `description` (required), `tools`, `disallowedTools`, `model`, `skills`, `memory` (`project` scope gives `.claude/agent-memory/<name>/`), `maxTurns`, `isolation: worktree`, `background` [27] | plugin agents ignore `hooks`, `mcpServers`, `permissionMode` [3][27]; delegation is by description match; nesting up to 3 layers by default; at least 20 concurrent [27] | one file per role (researcher, verifier, editor, figure maker, publisher) |
| Skill | `skills/<name>/SKILL.md`; `description`, `paths`, `disable-model-invocation`, `context: fork` with `agent:` [26] | slash commands are merged into skills; plugin skills are `/plugin:name` [26][3] | setup, idea, verify, build, publish as skills |
| Hook | `hooks/hooks.json`, same shape as settings [3] | fires for the whole session, not only when the plugin's skills run [3] | enforce "no merge with unverified claims"-style rules |
| Cost | every non-hidden skill/agent description sits in context each turn; subagent descriptions warn above 15,000 tokens total [1][27] | keep descriptions short; `disable-model-invocation` on rarely-used skills | a team of many agents has a real context cost |

Tension to resolve: subagent `memory` and a plugin-delivered mechanic fit the "mechanic vs instance" split in-house, with the plugin as mechanic and the generated repo files as instance. The in-house briefing on skills versus subagents applies: a skill for a procedure, a subagent for an independent context (verifier, reviewer).

## Verdict table (consolidated)

| Component | Verdict |
|---|---|
| Claude Code plugin + marketplace repo | adopt |
| Copier for generating and updating the project | adopt |
| Issue forms + labels + Projects single-select Stage | adopt |
| CODEOWNERS and suggested-change review | adopt |
| Vale, markdownlint, lychee as CI checks | adopt |
| Claim ledger + independent verifier agent | adopt (build) |
| Root map (`CLAUDE.md` importing `AGENTS.md`), nested rules with `paths:` | adopt |
| Generated structural map with a freshness check | adapt (build) |
| `llms.txt` for the published edition | adapt |
| Quarto or MyST as build engine | study, decide after the first chapter builds |
| Manubot CI shape | study |
| STORM-style perspective questions | adapt |
| Leanpub, Atlas | study |
| Curvenote, AI Scientist as model | avoid |

## Standard terminology

- **Plugin** — a directory of skills, agents, hooks, MCP servers installed as one unit.
- **Marketplace** — a catalog (`marketplace.json`) listing plugins and where to fetch them; not a hosted store.
- **Subagent** — a Markdown-defined assistant with its own context window, chosen by its `description`.
- **Skill** — a `SKILL.md` procedure loaded when relevant or run as a slash command.
- **Issue form** — a YAML template in `.github/ISSUE_TEMPLATE/` that structures new issues and can apply labels.
- **CODEOWNERS** — a file mapping paths to required reviewers.
- **Suggested change** — an inline PR review comment holding a proposed exact edit.
- **Single-sourcing** — one source (Markdown) built to many outputs.
- **Developmental edit / copyedit / proofread** — structure and argument; sentence-level style and correctness; final error pass.
- **Fact-check (magazine-style)** — every statement of fact verified against a source, as opposed to an agreed subset [19].
- **Claim ledger** — a registry of factual claims with source and status (my term; related to claim registries and standoff annotation).
- **Repo map** — a short structural description of a repository for agents.
- **Progressive disclosure** — loading detail only when an agent touches the relevant path.

## What we did not ask but should have

- **Who is the user of the generated repo?** A private repo by default means org-sync and marketplace access need git credentials on each machine [4]; cloud sessions do not load local plugins [1].
- **Cost of the agent team in context**: every description is paid on every turn [1][27]. A measured budget (tokens per turn at idle) should be a check in the setup skill.
- **Plugin evals**: Claude Code now documents testing plugins with evals [1]; the package should ship them for the verifier and setup flows.
- **Idempotence and rerun**: the setup agent must be safe to run twice (Copier handles this for files [5]; labels and Projects need `gh` calls that tolerate existing objects).
- **Licensing of sources and figures**: not researched here; needed before a public book.
- **Fact-check of the agent-readable edition**: the full-prose edition read by agents must carry the same ledger, or agents will quote unverified text.
- **Rate limits and concurrency** of many agents against the GitHub API: not researched.

## Open questions

1. Does a skill or hook exist natively to dispatch an agent from an issue label, or must the package provide a dispatcher? (No native mechanism was found in the pages read; the hooks reference was not read.)
2. Can agents post suggested changes through the API in the multi-line form reliably? Needs a small experiment.
3. Which build engine (Quarto, MyST, Pandoc-based custom) handles a visually rich book with infographics plus agent-readable Markdown from one source? Not decided by this research.
4. Is `AGENTS.md` worth keeping beside `CLAUDE.md`, given the import route [6][25]? Depends on whether non-Claude agents will read the repo.
5. How should the claim ledger tie to annotation selectors (quote/prefix/suffix) so it survives edits? See the in-house annotation survey.
6. Searches not run or incomplete: Bookdown (redirected, not re-fetched), PubPub (403), Distill, Overleaf git bridge, OpenAI and Gemini deep research vendor pages, DeepWiki features, alex and write-good, Cookiecutter, GitHub template repositories, Pandoc. No conclusions are drawn on them.

## REFERENCES

1. [Plugins overview, Claude Code docs](https://code.claude.com/docs/en/plugins) (read 2026-12-09)
2. [Create a marketplace, Claude Code docs](https://code.claude.com/docs/en/plugin-marketplaces)
3. [Add components to a plugin, Claude Code docs](https://code.claude.com/docs/en/plugins/components.md)
4. [Host and maintain a marketplace, Claude Code docs](https://code.claude.com/docs/en/plugins/host-marketplace.md)
5. [Updating a project, Copier docs](https://copier.readthedocs.io/en/stable/updating/)
6. [How Claude remembers your project (CLAUDE.md, rules, AGENTS.md), Claude Code docs](https://code.claude.com/docs/en/memory)
7. [Subagents and nested CLAUDE.md loading, Claude Code docs](https://code.claude.com/docs/en/sub-agents)
8. [The /llms.txt proposal, Jeremy Howard](https://llmstxt.org/)
9. [Configuring issue templates, GitHub Docs](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/configuring-issue-templates-for-your-repository)
10. [About Projects, GitHub Docs](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)
11. [About code owners, GitHub Docs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
12. [Vale documentation](https://docs.vale.sh/)
13. [markdownlint, David Anson](https://github.com/DavidAnson/markdownlint)
14. [lychee link checker](https://github.com/lycheeverse/lychee)
15. [Incorporating feedback in your pull request (suggested changes), GitHub Docs](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/incorporating-feedback-in-your-pull-request)
16. Rao, Wong, Callison-Burch. URL-level hallucination in LLMs and deep research agents, [arXiv 2604.03173](https://arxiv.org/abs/2604.03173) (as summarized by search results; not read in full)
17. [DeepTRACE: Auditing Deep Research AI Systems, arXiv 2509.04499](https://arxiv.org/pdf/2509.04499) (as summarized by search results; not read in full)
18. Shao et al. [Assisting in Writing Wikipedia-like Articles From Scratch with Large Language Models (STORM), arXiv 2402.14207](https://arxiv.org/abs/2402.14207) (abstract only)
19. [Guide to fact-checking investigative stories, GIJN](https://gijn.org/guide-to-fact-checking-investigative-stories/) and related results: [Poynter, 5 fact-checking questions editors should ask](https://www.poynter.org/news/5-fact-checking-questions-editors-should-ask); [fact-check workflow skill](https://skills.sh/jamditis/claude-skills-journalism/fact-check-workflow) (search snippets only, no single standard found)
20. [Manubot rootstock](https://github.com/manubot/rootstock)
21. [Quarto manuscripts](https://quarto.org/docs/manuscripts/)
22. [textlint](https://github.com/textlint/textlint)
23. [Why Your Deep Research Agent Fails? (DeepHalluBench), arXiv 2601.22984](https://arxiv.org/html/2601.22984) (search summary only)
24. [ReportBench, arXiv 2508.15804](https://arxiv.org/pdf/2508.15804) (search summary only)
25. [AGENTS.md](https://agents.md/)
26. [Skills, Claude Code docs](https://code.claude.com/docs/en/skills)
27. [Custom subagents, Claude Code docs](https://code.claude.com/docs/en/sub-agents)
28. [Gitingest and Repomix overview, OpenReplay](https://blog.openreplay.com/git-repos-llm-ready-text/) (search snippet)
29. [MyST Document Engine and Jupyter Book 2](https://jupyterbook.org/stable/authoring/mystmd/) and [Towards Jupyter Book 2 with MyST-MD](https://ebp.jupyterbook.org/en/latest/blog/2024-05-20-jupyter-book-myst/) (search summary)
30. [The 5 Writing Modes of Leanpub](https://leanpub.com/read/manual/leanpub-auto-the-5-writing-modes-of-leanpub)
31. [Atlas documentation, O'Reilly](https://docs.atlas.oreilly.com)
32. [Copier documentation](https://copier.readthedocs.io/en/stable/)
33. Jiang et al. [Into the Unknown Unknowns (Co-STORM), arXiv 2408.15232](https://arxiv.org/pdf/2408.15232) (search summary)
34. [GPT Researcher](https://github.com/assafelovic/gpt-researcher)
35. Lu et al. [The AI Scientist, arXiv 2408.06292](https://arxiv.org/abs/2408.06292) (abstract only)
