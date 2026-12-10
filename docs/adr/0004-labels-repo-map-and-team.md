# ADR 0004: Labels, the repository map, the default team, and the claim ledger

*Status: proposed · 2026-12-09 · research: `../research/general/synthesis.md` (sections 1, 4 and 5) and the theme reports on the editorial workflow and on notes and linking*

## Context

A project is run through its GitHub repository: ideas, research, drafting, checking and publishing are issues that agents pick up. Four things have to be decided so that an agent arriving in the repository knows what kind of work an issue is, where things go, who does what, and what "checked" means.

Constraints found by the research:

- An in-house decision already settles progress tracking: the native issue status carries progress and the live claim, labels carry who waits and why, and there are no progress labels [1].
- Issue forms can apply labels only if the labels already exist, and the feature is in public preview [2].
- No native mechanism routes an issue label to an agent; subagents are chosen by their description [3].
- The host reads `AGENTS.md` only when no `CLAUDE.md` exists, the documented bridge is an import, root instruction files should stay under about 200 lines, and rule files with a `paths:` field load only when matching files are touched [4]. `AGENTS.md` itself is plain Markdown with no required fields [5].
- Every listed skill and agent costs context on every turn [6].
- The link between a sentence and its source is the measured weak point of research agents: citation accuracy between 40 and 80% across audited systems [7], 3 to 13% of cited URLs hallucinated [8], and errors that build up along the research trajectory [9].

## Decision 1: labels name the kind of work; everything else lives where it is native

The label set is a data file. `quiresmith labels sync` creates or updates each label (`gh label create --force`), never deletes one, and reports labels in the repository that the file does not know.

| Label | Meaning |
|---|---|
| `idea` | A thought to keep. Not yet work. |
| `research` | Find and read sources; produce notes. |
| `verify` | Check claims against their sources. |
| `structure` | Outline, order, splitting or merging of outputs. |
| `draft` | Write or revise prose. |
| `figure` | Make or fix a figure. |
| `publish` | Build and release an edition or an article. |
| `tooling` | The project's own machinery: map, labels, team, checks. |
| `needs-human` | Waiting on a person, with the reason in the issue. |
| `blocked` | Blocked by something that is not another issue. |

The first five (`idea`, `research`, `verify`, `structure`, `tooling`) are the ones the design brief named; `draft`, `figure` and `publish` complete the cycle. Names are data, so a project that already uses another name for `needs-human` changes one line.

| Information | Where it lives | Why |
|---|---|---|
| Kind of work | Label | Set once, at creation. |
| Progress, and who has claimed it | Native issue status, set by the agent when it starts; best effort, never a dependency [1] | One place; no label to forget to remove. |
| Blocked by another issue | Native issue dependency | Queryable without a convention. |
| Waiting on a person | `needs-human` | Who and why is what labels are kept for [1]. |
| Editorial stage of a chapter (`outline`, `draft`, `edited`, `verified`, `published`) | A field in the chapter's front matter | The stage belongs to the text, and one issue may touch several chapters. |
| Which output an issue is about | A line in the issue body, filled by the form | A label per chapter does not scale. |
| Which role handles it | Derived from the kind through the `route` of its entry in the label list | No `role:` labels to keep in step. |

Not used: `stage:*`, `status:*`, `role:*` labels, and a Projects board. Issue forms are scaffolded after the labels, one per kind where a form helps, and the setup works without them.

## Decision 2: one data file is the map; the files agents read are generated from it

`map.yaml` at the root is the single source:

```yaml
areas:
  - path: chapters/
    holds: One Markdown file per chapter; the source of every edition.
    kinds: [draft, structure]
    roles: [editor]
    rules: .claude/rules/chapters.md
  - path: claims/
    holds: One ledger per output file; who checked what against which source.
    kinds: [verify]
    roles: [verifier]
    rules: .claude/rules/claims.md
  - path: build/
    holds: Rendered editions.
    generated: true
```

- `quiresmith map` writes a table from it into `AGENTS.md`, between two markers. Text outside the markers is the project's.
- `CLAUDE.md` is one import line for `AGENTS.md` plus notes specific to the host [4].
- Each area may have a rule file under `.claude/rules/` whose `paths:` field matches the area. The rule file is created once and then belongs to the project; the check only verifies that its paths agree with the map.
- `quiresmith map --check` fails when a top-level directory has no entry, when an entry's path does not exist, when the table in `AGENTS.md` differs from what the map would generate, or when the root file passes 200 lines.

Default layout written by setup (a project may rename areas; the map is what agents trust):

```
chapters/   notes/   sources/   claims/   figures/   research/   build/
team/   .claude/   .github/
map.yaml   editions.yaml   AGENTS.md   CLAUDE.md   README.md   .quiresmith.yaml
```

Routing: the root text makes the main session the managing editor. The `work` skill reads an issue's kind label, looks up its route, sets the native status, and delegates to the role named there. The label list (`labels.yaml`) is the one source of the kinds: each entry carries the label's colour and description, its `route`, and the fields of its issue form, so the GitHub labels, the routing table in `AGENTS.md` and the issue forms cannot drift apart. A project changes or adds entries under `labels:` in `.quiresmith.yaml`, merged by name with the package's list; `quiresmith map --check` fails on an area kind that is not a label.

```yaml
- {name: research,  route: {to: researcher, then: verifier}}
- {name: verify,    route: {to: verifier}}
- {name: structure, route: {to: editor}}
- {name: draft,     route: {to: main, then: editor}}
- {name: figure,    route: {to: figure-maker}}
- {name: publish,   route: {to: "skill:publish"}}
- {name: idea,      route: {to: "skill:capture"}}
- {name: tooling,   route: {to: main}}
```

## Decision 3: the default team is four subagents and five skills

The rule for choosing: a **subagent** when the work needs a fresh context (independence from whoever wrote the text), a different set of tools, or wide reading that would flood the main conversation; a **skill** when it is a procedure that needs the conversation with the owner or coordinates the others.

| Role | Form | Why this form | May write |
|---|---|---|---|
| researcher | Subagent | Wide reading; returns notes, not page dumps. Asks its questions from several perspectives before reading, as STORM does [10]. | `notes/`, `sources/`, `research/` |
| editor | Subagent | Fresh eyes on a draft; marks body against detail (ADR 0003). | Findings on the issue; suggested edits in `chapters/` |
| verifier | Subagent | Must not share the writer's context or its wish to be right. | `claims/` only |
| figure maker | Subagent | Iterative rendering with its own tools; long output. | `figures/` |
| (writer, managing editor) | The main session | Drafting needs the whole conversation and the owner. | `chapters/` |
| `setup` | Skill | An interview: "I want to write X", then the repository, layout, labels, map and team. | The scaffold |
| `capture` | Skill | An idea into an issue and, if wanted, a note. | Issues, `notes/` |
| `work` | Skill | The dispatcher above. | Issue status |
| `publish` | Skill | Build, run the checks, show the report, release on the owner's yes. | `build/`, a release |
| `team` | Skill | Overlay items, distilling from memory, checks and upgrades (ADR 0001). | `team/` |

One routable agent per role, to keep the listing small [6]. The skills are rendered into the project as `quiresmith-<verb>`, so a personal skill of the same short name cannot shadow them (ADR 0002). Role agents are rendered into the project from the package's base and the project's overlay (ADR 0001). A writer subagent is left out of v1 on purpose; see "How to revisit".

## Decision 4: a claim ledger, and a verifier that cannot mark its own work

**Format.** One JSON Lines file per output file, `claims/<file-stem>.jsonl`, one row per factual claim as used in that file:

```json
{"id": "c-0312", "text": "The estimate stayed within 5% over four years.", "where": {"file": "chapters/03-estimate.md", "quote": {"exact": "stayed within 5%", "prefix": "years of records and ", "suffix": "."}}, "sources": [{"key": "smith2021", "locator": "p. 14", "quote": {"exact": "deviation never exceeded 4.8%", "prefix": "the ", "suffix": " in any"}}], "status": "supported", "written_by": "main", "checked_by": "verifier", "checked_at": "2026-12-09", "note": ""}
```

- `where.quote` and each source `quote` are text-quote selectors: the exact passage with a little context on each side. Position offsets are not used, because they break on any edit [11].
- Sources are entries in one CSL-JSON file with frozen keys [12]; the text cites them as `[@key]`.
- The full text of a source, which the quote check reads, is a local cache (`sources/text/`, ignored by git by default), not part of the repository. Ledger rows keep only the short quotes. A copyrighted source then never enters a repository that may later be shared or made public.
- A row may point at a note. Separate claim notes are not part of v1.

**Statuses.** `unchecked`, `supported`, `unsupported`, `unverifiable`, `contested`, `retired`.

| Who | May write |
|---|---|
| Whoever drafts | New rows, with status `unchecked` only |
| The verifier | Any status, with `checked_by`, `checked_at`, and for `supported` at least one source quote |
| The linter | `retired`, when the sentence a row points at no longer exists |

**Separation of the verifier**, in three layers, the first two deterministic:

1. **Data rules, checked by `quiresmith claims check`.** A row whose `checked_by` equals its `written_by` is an error. A `supported` row with no stored source quote is an error. When the source's text is in the local cache, the quote must be found in it. Cited URLs are tested for liveness (with `lychee` when installed [13], otherwise with the standard library); a liveness check alone removed most non-resolving citations in one study [8].
2. **A change rule.** The verifier's work is committed as one commit of its own (by the calling session, since the verifier has no shell, so the trailer is the caller's attestation), and that commit may touch only `claims/`. Checking the commit, and not the working tree, keeps the rule valid while other agents edit the same checkout.
3. **Tools.** The verifier's rendered agent lists `Read, Grep, Glob, WebFetch, Write, Edit`: no `Bash`, and no `memory` field, because `memory` adds write tools that work outside the memory directory [3]. A `PreToolUse` hook denies its `Write` and `Edit` calls outside `claims/` (the project's, or that of another registered git worktree of it). The hook can sit in the verifier's own front matter, scoped to it, or in the project settings, matched on the `agent_type` field that the hook input carries when a tool call comes from a subagent [14]. Front-matter hooks of a project agent run only after the folder's workspace trust dialog is accepted, and a `-p` session does not count [14], so headless runs need the settings variant. The first build tests both; layers 1 and 2 do not depend on them.

The verifier's procedure: for each row, open the source by its address, find the passage, store the quote, set the status. It receives the claim, its location and the source keys. It does not receive the writer's reasoning.

**Publishing.** The `publish` skill refuses a public cut that contains `unsupported` rows. `unchecked` rows are counted in the build report and do not block. Publishing is the one irreversible step, and it waits for the owner's yes.

## Options considered and not taken

| Option | Why not |
|---|---|
| Stage and role labels (proposed by the workflow report) | Duplicates the native status and the front matter; contradicts the in-house decision [1]. |
| A Projects board | A mirror to keep in step; nothing in v1 reads it. |
| The map as hand-written prose in `AGENTS.md` | Cannot be checked against the directory tree, and goes stale. |
| One file per claim (proposed by the notes report) | Right when claims are reused across outputs; heavier than needed for the first projects. A row can become a note later without changing the row's fields. |
| The writer verifies its own claims in a second pass | The check would inherit the writer's reasoning. Independence from that reasoning is the reason the role exists. |
| Every role as a subagent, including setup and publish | They need the owner in the conversation; a subagent returns a summary and cannot interview. |

## Consequences

- An agent can tell from one label what an issue is, from the map where its output goes, and from the route who should do it.
- There is no label to remove when work finishes, and no board to update.
- The map can be checked by a command, so a new top-level folder without an entry is caught at the next check.
- Every factual claim costs a ledger row. For a long work that is thousands of rows; the format is line-based so that diffs stay readable.
- "Verified" has a definition a program can test: a different checker, a stored quote, a live address.
- The verifier's write guard is partly untested. Until the hook is confirmed, separation rests on the data rules and the change rule.

## How to revisit

- **Labels:** if agents or the owner keep filtering by something that is not a kind (a priority, an output), add it as data in the label file; do not add progress labels.
- **Map:** if `AGENTS.md` passes 200 lines because of the table, move the table to a file agents open when they need it (linked, not imported: an imported file loads with the root and costs the same context [4]), and keep only the routing rule at the root.
- **Team:** add a writer subagent when chapters are drafted in parallel and the main session becomes the bottleneck. Remove a role whose issues are, in practice, always handled by the main session.
- **Ledger:** move to claim notes when the same claim appears in three or more outputs. Add a `checked_against` hash of the source text when sources are re-fetched and drift becomes a real problem.
- **Verifier:** if the hook test fails, keep layers 1 and 2 and run the verifier in a separate checkout with only `claims/` writable. The subagent `isolation: worktree` field is not enough on its own: its copy branches from the default branch, not from the session's uncommitted draft [3].

## REFERENCES

[1] In-house. ADR-0001: Native issue statuses carry the live claim; labels keep who and why (ge package). 2026-11-26. [github.com/addaix/ge](https://github.com/addaix/ge/blob/main/docs/decisions/0001-native-issue-statuses.md)

[2] GitHub Docs. Syntax for issue forms. [docs.github.com](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms)

[3] Anthropic. Create custom subagents. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/sub-agents](https://code.claude.com/docs/en/sub-agents)

[4] Anthropic. How Claude remembers your project (CLAUDE.md, AGENTS.md, rules, imports). Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/memory](https://code.claude.com/docs/en/memory)

[5] AGENTS.md. A README for agents (stewarded by the Agentic AI Foundation under the Linux Foundation). [agents.md](https://agents.md/)

[6] Anthropic. Plugins overview. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/plugins](https://code.claude.com/docs/en/plugins)

[7] Venkit PN, Laban P, Zhou Y, Huang KH, Mao Y, Wu CS. DeepTRACE: auditing deep research AI systems for tracking reliability across citations and evidence. 2025. [arXiv:2509.04499](https://arxiv.org/abs/2509.04499) (abstract read)

[8] Rao D, Wong E, Callison-Burch C. Detecting and correcting reference hallucinations in commercial LLMs and deep research agents. 2026. [arXiv:2604.03173](https://arxiv.org/abs/2604.03173) (abstract read)

[9] Zhan Y, Fan T, Huang L, Guo Z, Huang C. Why your deep research agent fails? On hallucination evaluation in full research trajectory. 2026. [arXiv:2601.22984](https://arxiv.org/abs/2601.22984) (abstract read)

[10] Shao Y, Jiang Y, Kanell TA, Xu P, Khattab O, Lam MS. Assisting in writing Wikipedia-like articles from scratch with large language models (STORM). 2024. [arXiv:2402.14207](https://arxiv.org/abs/2402.14207) (abstract read)

[11] W3C. Web Annotation Data Model. W3C Recommendation, 2017-02-23. [w3.org/TR/annotation-model](https://www.w3.org/TR/annotation-model/)

[12] citeproc-js. CSL-JSON markup. [citeproc-js.readthedocs.io](https://citeproc-js.readthedocs.io/en/latest/csl-json/markup.html)

[13] lycheeverse/lychee. README (Apache-2.0 or MIT). [github.com/lycheeverse/lychee](https://github.com/lycheeverse/lychee)

[14] Anthropic. Hooks reference (SubagentStart, PreToolUse). Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/hooks](https://code.claude.com/docs/en/hooks)
