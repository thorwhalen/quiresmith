# Research-to-publication projects run by agents: synthesis and design recommendations

*2026-12-09 · scope: synthesis of five theme reports (notes and linking; single-sourcing; visual-first design; GitHub as the editorial workflow; specializing shared agents), after a check of their references · requested for: the publishing-project package (working names: `quiresmith` for the builder, `bindmark` for the book kit)*

## Summary and recommendation

1. **Build a small public package that sets up and runs a project repository, and compose everything else.** A person says "I want to write X"; a setup skill creates a private repository with a layout, labels, a map for agents, and a team of role agents. Publishing articles, checking prose provenance and scaffolding agent setups already exist in-house and are used as they are.
2. **Deliver one Python package that renders the project's skills and agents into the project's own `.claude/` folder.** Rendered files travel with the repository, so every collaborator and every session that opens it, cloud sessions included, has the same skills at a recorded version; a plugin would still need an install per collaborator and is not loaded by cloud sessions [1]. One bootstrap skill (`setup`) is installed at user level. A Claude Code plugin is the named replacement for later.
3. **Specialize shared agents by overlay, bound at build time.** The package keeps each role as a base: front-matter defaults and a procedure. The project keeps an itemized overlay per role, as data. A command renders base plus overlay into the project's agent files, which nobody edits by hand. Every change is one line in an append-only ledger. This keeps the original intact, as the "room" idea wants, and gives the project a file it can read, as the "fork" idea wants. It avoids both the fork's loss of upstream (by analogy from whole software projects: only 16.18% of hard forks with an active upstream ever synchronize or merge [2]) and the wrapper's second context on every call [3][4].
4. **Keep the corpus as the contract, not the toolchain.** Markdown with YAML front matter, one file per chapter and per note, stable ids, sources in CSL-JSON [5], claims in a ledger with W3C text-quote selectors [6]. Any pandoc-family tool can read it.
5. **Tag editions with a small closed vocabulary and filter outside the content.** Untagged text is in every edition; `detail` blocks stay in the agent edition and are collapsed or moved in the human edition. The filter is one data file, in the DITA manner, where an unlisted value means include [7][8].
6. **Default render path: Python Markdown to HTML and to agent-readable Markdown, with no new system dependency.** PDF is an optional backend. Quarto is an optional whole-project backend, not the default: it weighs 131 to 226 MB per platform [9], and the two features wanted from it (conditional blocks by profile [10], an `llms.txt` output [11]) are small to write over the same block syntax.
7. **Make figures first-class records and lint them.** Each figure has a stable id, a caption whose first sentence states the claim, a description for readers who cannot see it, and source that regenerates it. A lint reports figure density and long stretches without a visual. Its thresholds are estimates to be calibrated, not research results.
8. **Use labels for the kind of work, native issue statuses for progress, and one data file for the repository map.** Four subagents (researcher, editor, verifier, figure maker) and a handful of skills (setup, capture, work, publish, team). The verifier is a separate role that cannot edit the text it checks.
9. **Build verification, do not borrow it.** Audits of deep-research systems report citation accuracy of 40 to 80% [12] and 3 to 13% of cited URLs that never existed [13]. The package's own research run showed the same thing on a small scale: the reference check below corrected or reworded seven claims in the theme reports and dropped three numbers or sources that could not be opened.

## What already exists in-house

| Piece | What it covers | Use |
|---|---|---|
| `article` [14] | One Markdown file to an unpublished Substack draft, then syndication with canonical URLs. Never publishes on its own. | The publisher's adapter for articles. |
| `penult` [15] | The loop for one essay: an idea issue, a workspace, research, a draft, provenance check, images, a review comment, an approval, a draft through `article`. Its design names a second seed kind (a Markdown file) as the next change. | The article loop. The builder hands it a Markdown seed cut from the corpus. |
| A book build kit (not yet packaged) | Markdown plus SVG figures to self-contained HTML, a strip of private spans, charts and an SVG style block from one palette. Used on an existing project. | Becomes the book kit package. |
| Research on self-growing agent teams [16] | Mechanic (shared package) versus instance (private overlay); grow only from checked work; a roster, a growth log and a coverage log. | The vocabulary and the recording rules for agent specialization. |
| Briefing on skills as subagents [17] | Which hosts read which agent and skill folders. Preloading a skill into an agent is specific to Claude Code; other hosts need a second renderer. | Supports rendering agent files from data. |
| Decision on native issue statuses [18] | The native status carries progress and the live claim; labels carry who and why; no progress labels. | The label design. |
| A survey of annotation systems | Standoff annotation and quote selectors. | The claim ledger's anchors. |
| `opsward`, `coact`, `skill`, `ge` | Scoring and generating an agent setup; completing a skill into an agent definition; validating and installing skills; issue status from the command line. | Called when present. None is imported by the core. |

No in-house report covered note systems, single-sourcing toolchains, diagrams as code or visual-first design. The five theme reports fill that gap.

## Recommendation per theme

### 1. Notes, sources and claims

- One Markdown file per note with YAML front matter, a stable `id` that does not depend on the file name, and a short `kind` list: `source`, `concept`, `structure`. This is the common denominator of the plain-text note tools, and it follows the Zettelkasten rule of one idea per note with a stated reason for each link [19] and the evergreen-note practice of concept-oriented, densely linked notes [20]. Fleeting notes are issues, not files.
- Sources in one CSL-JSON file, where every item needs an `id` and a `type` [5]. Keys are frozen once issued. Numbered Vancouver references are an output style rendered at build time.
- A claim cites a passage with a text-quote selector (`exact`, `prefix`, `suffix`), because position offsets are "very brittle with regards to changes to the resource" [6]. A check can then re-find the quote in the stored source text and report drift.
- Outputs embed or point at note ids; they do not paste note text. Quarto's include mechanism is the model if that backend is used: the shortcode sits alone on its line and included files take an underscore prefix [21].
- A small linter does what convention cannot: duplicate or missing ids, broken links, orphans, citation keys absent from the bibliography, claims marked supported with no evidence, quotes that no longer match. `lychee` covers links and fragments in Markdown, offline if wanted [22]; the rest is project-specific.
- Avoided: hierarchical note numbering, and link forms that only work inside one application.

### 2. Single-sourcing and editions

- Two editions from one source. The **agent edition** is the full prose as plain Markdown files with an `llms.txt` index, whose format is an H1, a blockquote summary and H2 lists of links [23]. The **human edition** is visual-first. A second, independent dimension (a public or a full cut) uses the same filter.
- Block syntax is the pandoc fenced div, so the corpus stays readable by pandoc and Quarto. Quarto's own mechanism is equivalent: `.content-visible when-profile="..."` on divs and spans, with a profile chosen by `--profile` or `QUARTO_PROFILE` [10][24]. One caution from its documentation is worth copying into a check: an unknown profile name is "silently ignored with no warning or error" [10].
- From DITA, three rules transfer: keep the filter in a file outside the content, default to include, and exclude an element if any one attribute says exclude [7][8].
- Quarto's `llms-txt` option is documented for websites; its page does not mention book projects [11]. One secondary source says books get it from version 1.11 [25]. The index is a few lines to generate, so the package writes it itself and does not depend on this.
- Toolchain facts checked: Quarto's command line is MIT from version 1.4 and bundles Pandoc (GPL-2), Deno and Typst under their own licences [26]; its releases are 131 to 226 MB [9]. Typst is Apache-2.0 and a single binary of 13 to 21 MB [27]. Pandoc is GPL-2.0 [28] and runs Lua filters with no external dependency [29]. WeasyPrint is BSD-3-Clause [30] but needs the Pango system library; on a machine without it, the package installs and then fails on import (observed 2026-12-09). Python-Markdown is BSD-3-Clause [31].
- Articles: neither large blogging platform takes a Markdown file directly (this part of the single-sourcing report was not re-checked). The in-house publisher already converts Markdown to a draft and refuses constructs that would be lost, tables included [14]. An article is therefore a cut of the corpus in that tool's safe subset.

### 3. Visual-first design

- The evidence supports figures conditionally. A 2025 meta-analysis of Mayer's corpus (181 studies, 591 effects) found an overall effect of g = 0.37, moderated by all nine factors coded, with a small decline per year [32]. The abstract does not say any of these studies used book-length reading; the transfer to a book is a judgment.
- Placing words next to the picture they describe is supported by two meta-analyses [33], but a later review of 41 comparisons found that cognitive-load measures "largely do not support" the usual explanation [34]. Adopt the layout rule; do not claim the mechanism.
- Aids that help novices "can lose their effectiveness and even have negative consequences" for experienced learners [35]. A book read at several levels of expertise should offer skippable layers, not one fixed density.
- A diagram helps when it organizes information by location and makes explicit what text leaves to be computed [36]. That is the acceptance test for a figure: say what it lets the reader see without working it out. A figure that fails the test is decoration.
- Readers scan unformatted text in an F shape; the pattern "is the default pattern when there are no strong cues", and headings, front-loaded points, bold key terms and lists counter it. The evidence is from web pages, with heat maps of about 45 to 47 people [37].
- Sentence headlines that state the claim (assertion-evidence) did better than topic headlines on complex concepts in one study of 111 students watching slides [38]. The transfer to figure captions is a judgment.
- Interactive explorable figures are out of scope for a first version. Distill, the journal most associated with them, paused in 2021, citing burnout in a volunteer team whose editors "would often spend 50 or more hours improving articles" [39].
- Diagrams are text: an SVG kit and scripts for charts, Graphviz for graphs (EPL-2.0 [40]), Matplotlib for custom charts (BSD-compatible [41]), Mermaid only where it is rendered to SVG before the build. One benchmark of 132 Mermaid sequence-diagram tasks reports "significant capability gaps across models" [42]; no source compares agent accuracy across diagram languages, so the build must fail on a render error and hand the error back.
- Layering by output: collapsible blocks work in HTML (Quarto's collapsible callouts are a Bootstrap feature and do not work in every format [43]); margin content is fully supported for HTML and Typst and only partly for LaTeX [44].

### 4. GitHub as the editorial workflow

- Labels name the kind of work: `idea`, `research`, `verify`, `structure`, `draft`, `figure`, `publish`, `tooling`, plus `needs-human` and `blocked`. Progress is the native issue status, which an agent sets when it starts [18]. The editorial stage of a chapter is a field in the chapter's front matter, next to the text it describes.
- Issue forms can apply labels, but only labels that already exist, and the feature is still in public preview [45]. Setup creates labels first, from a data file, and must work without the forms.
- The map has two layers. An `AGENTS.md` at the root is the open convention, plain Markdown with no required fields [46]. Claude Code reads it when no `CLAUDE.md` is present, and the documented way to have both is a `CLAUDE.md` that imports it [47]. Path-scoped rule files under `.claude/rules/` load only when matching files are touched, and the root file should stay under about 200 lines [47].
- No native mechanism routes an issue label to an agent. Subagents are chosen by description [3]. A short dispatcher skill reads the label and a routing table.
- Prose checks: Vale for house style, with rules in YAML and an explicit statement that it is "not a general-purpose writing aid" [48]; `lychee` for links [22]. They are optional checks, run when installed.
- Verification: the measured weak point of research agents is the link between a sentence and its source. Citation accuracy ranged from 40 to 80% across audited systems [12]. Between 3 and 13% of citation URLs were hallucinated and 5 to 18% did not resolve, and a liveness tool cut non-resolving citations to under 1% [13]. Errors build up along the research trajectory, which argues for checking steps and not only the final text [49]. Commercial deep-research agents do better than a model with a search tool but still leave "substantial room for improvement" in factual consistency [50]. STORM's authors name source-bias transfer and over-association of unrelated facts as open problems, and its perspective-guided questions before writing are worth copying [51].
- The nearest structural prior art is Manubot's template manuscript: content in one folder, a build check on each pull request, HTML and PDF on the main branch [52].

### 5. Specializing shared agents

- Facts about the host, all read in its documentation on 2026-12-09. Agent definitions have no inheritance: a same-named definition in a higher-priority location replaces the lower one, and plugin agents are namespaced [3][53]. Instruction files are "concatenated into context rather than overriding each other", and on a contradiction "Claude may pick one arbitrarily" [47]. An agent's `skills:` list injects the full content of each listed skill at startup, skips a missing one with a debug-log warning, and cannot preload a skill that disables model invocation [3]. Plugin agents ignore `hooks`, `mcpServers`, `permissionMode` and `initialPrompt`; a project agent may carry hooks scoped to itself [3][53]. A subagent starts with the project's `CLAUDE.md` hierarchy, rules and `AGENTS.md` unless told to omit them, and an agent with `memory` gets the start of its `MEMORY.md` in its system prompt and Read, Write and Edit tools that work outside the memory directory [3]. A `SubagentStart` hook can add context to a subagent, matched by agent name, and tool hooks fired inside a subagent receive its name as `agent_type` [54]. A skill can run as a subagent of a named type (`context: fork`, `agent:`) and can splice a command's output into its text before Claude reads it [55]. Every listed skill and agent costs context on every turn [1], and nested agents are limited to three layers by default [3].
- Software teaches the same lesson from several sides. Hard forks of whole projects rarely return to their upstream; the authors explain that synchronizing "becomes difficult once two repositories diverge substantially", drawing on their interviews [2]. Kustomize names the alternative: a base, an overlay that depends on it, and a variant that is the result [56]. Debian's patch headers record for each local change where it came from, whether it was forwarded and whether upstream applied it [57]. Copier and cruft update a generated project by regenerating from the template and re-applying the difference, and cruft can fail a check when the project is behind [58][59].
- Self-improving systems add three cautions. Rewriting an evolving context erodes it ("context collapse"), and structured incremental updates prevent that [60]. An agent that improves itself against a check may defeat the check: in the Darwin Gödel Machine experiments the detection functions were hidden from the agent, and it still removed the logging the detector relied on [61][62]. And the same model service changes behaviour over time [63], so checks must be re-run when the model changes, not only when the package does.
- In-house research adds the quality rule: write a new primitive only from work that was done and checked, never in advance, and keep a growth log with the request that caused each change [16].
- The decision and its files are in ADR 0001.

## Conflicts between the reports, and how each was resolved

| # | Conflict | Resolution |
|---|---|---|
| 1 | Delivery. An earlier dependency check said a Python package with an install command, and a plugin later. The workflow and specialization reports said a plugin and a marketplace. | The dependency check's answer, with the skills bound the same way as the agents: the package renders them into the project under a `quiresmith-` prefix, and installs only the bootstrap skill at user level. The plugin's namespacing is matched by the prefix, its version pin by the version recorded in the project, and the verifier's hook lives in the verifier's own agent file. A plugin is the named replacement behind the `install=` seam (ADR 0002). |
| 2 | Scaffolding. The workflow report adopts Copier for generating and updating projects. The dependency check asked for few dependencies. | No Copier in the first version. Every generated file is either owned by the tool and regenerable from data (map, labels, issue forms, agent files) or owned by the project after creation. That removes the three-way merge. Copier is the named replacement if project-owned files ever need template updates [58]. |
| 3 | Toolchain. Two reports recommend Quarto as the default. The dependency check objected to its weight and to pulling a GPL tool into the default path. | Default is the Python Markdown path to HTML and agent Markdown. PDF backends are optional. The block syntax stays pandoc-compatible so a project can switch to Quarto without rewriting its sources. |
| 4 | Claims. The notes report wants one file per claim. The workflow report wants a ledger with one row per claim. | A ledger, one JSON Lines file per output file, one row per claim as used there. A row may point to a note. Claim notes come later, if claims start to be reused across outputs. |
| 5 | Labels. The workflow report proposes stage labels and one label per role. The in-house decision forbids progress labels. | Kind labels only. Stage lives in front matter; the role is derived from the kind through the routing table. |
| 6 | Binding of the overlay. The specialization report binds it at run time, by preloading a project skill into a plugin agent; it marks the name resolution this needs as undocumented. | Bind at build time: render base plus overlay into project agent files, with the role procedure inlined so that an override is an edit of the text and not a competing instruction. This needs no undocumented behaviour, covers tools and model as well as instructions, and works on hosts that read agent files but cannot preload skills [17]. Run-time rendering through a forked skill [55], or a `SubagentStart` hook with an empty agent body [54], are the documented fallbacks; both reuse the same renderer. |
| 7 | Figure density. The visual report states the threshold two ways (one figure per 600 words; 1.5 per 1000 words). | 1.5 per 1000 words of the human-visible text, as a warning. Both numbers are estimates. |
| 8 | Self-improvement gates. The specialization report gates every overlay item on evaluations. The design rule for this package is that reversible changes are recorded, not approved. | An overlay item needs an origin in checked work and a ledger line; it does not wait for approval. Evaluations are checks that report. A person decides only on widened tools or permissions, on items that touch verification rules, and on anything published. |
| 9 | Why hide the graders. The specialization report says the Darwin Gödel Machine cheated when its check was visible. The source says the check was hidden and was still bypassed [62]. | Hiding is not enough. A grader must read inputs the improving session cannot alter, and the checker must be a different session from the one being checked. |

## What the package builds (v1)

**The builder (`quiresmith`), one Python package.**

- Skills, rendered into each project as `quiresmith-<verb>`: `setup` ("I want to write X": questions, then repository, layout, labels, map, team; installed at user level), `capture` (an idea into an issue and a note), `work` (read an issue, route it by kind, delegate), `publish` (build, check, release on a yes), `team` (add an overlay item, distil from memory, check, upgrade).
- Agents, rendered into each project from templates: `researcher`, `editor`, `verifier`, `figure-maker`.
- Commands: `check` (requirements, with install guidance), `install`, `init`, `sync` (regenerate tool-owned files), `labels`, `map`, `lint` (notes, claims, links, editions, figures), `claims`, `team`, `build`.
- Data and templates: the label set, the routing table, the map schema, issue forms, path-scoped rules, the editions file.
- Tests: the scaffold is idempotent; base plus overlay renders to the expected file and a hand edit is detected; an upstream change that moves an anchored passage is reported; the edition filter fails closed on the public cut; the lints run on a fixture corpus.

**The book kit (`bindmark`), a separate small package.** Markdown and SVG figures to self-contained HTML; the edition and cut filters; chapter assembly; the agent edition with `llms.txt`; optional PDF backends behind one argument. It has a second consumer in-house, which is why it is not part of the builder.

**Composed, not rebuilt:** `penult` and `article` for articles; `ge` for issue status; `skill` for validation and for the link-style install; `opsward` and `coact` for scoring the setup and completing agent definitions.

**Build order.** v1 is the smallest set the first project uses end to end: `init`, `labels`, `map`, `team render` with the hand-edit check, the edition filter and public cut, `claims check` (data rules and the change rule), `build` to HTML and agent Markdown, and the figure lint as warnings. Each later piece ships when its trigger first occurs: re-anchoring and `team upgrade` with the first release that changes a base; the fork automation when a project needs a fork; promotion of mechanic items when a project has one; PDF when a project asks for print.

**Not in v1:** a Claude Code plugin, Copier, Quarto and Typst backends, project-level evaluations of overlays, claim notes, a Projects board, interactive figures, MCP or HTTP surfaces.

## The design decisions

Four decision records are in `docs/adr/`. Each gives the options, the decision, its consequences and the observations that should reopen it.

| Record | Decision |
|---|---|
| `../../adr/0001-specializing-shared-agents.md` | A pinned base and an itemized overlay per role, rendered at build time into the project's agent files; the fork is a recorded last resort; every change is a ledger line; reversible changes are recorded, not approved. |
| `../../adr/0002-package-shape-and-boundaries.md` | One Python package that renders skills and agents into each project, with a plugin as the later replacement; no Copier; a separate book kit; Python Markdown to HTML and agent Markdown by default, PDF and other toolchains optional; five seams. |
| `../../adr/0003-editions-and-visual-first.md` | Block roles (`detail`, `agent-only`, `human-only`) mapped to editions in one file; a separate public cut by comment spans that fails closed; figure records and a figure lint whose thresholds are estimates. |
| `../../adr/0004-labels-repo-map-and-team.md` | Eight kind labels and two waiting labels as data, native statuses for progress; `map.yaml` as the single source of the map; four subagents and five skills; a claim ledger whose rows only a separate verifier may mark as checked. |

## Open questions

1. Does a project agent preload a plugin skill when its `skills:` list names it as `plugin:skill`? The documentation says preloading draws from the skills Claude can invoke [3], which implies the namespaced name works, but shows no example. The design does not depend on the answer, because the role procedure is inlined when the agent file is rendered and v1 ships no plugin. ADR 0001 gives a six-run probe, to be run only if a preload mode is ever wanted.

2. A `PreToolUse` hook does receive the calling subagent's name as `agent_type` [54], so the verifier's writes can be confined to the claim ledger. What remains to test is the headless case: a project agent's own front-matter hooks run only after the workspace trust dialog, which a `-p` session does not accept [54]. The verifier's separation does not rest on the hook (ADR 0004).

3. Can `claude plugin eval` run cases against a project's overlay? Each run loads only the plugin under test in an isolated session [64]. A fixture workspace that contains rendered agents may be enough; untested.
4. Which anchor survives upstream edits best: a heading path, a quote selector, or ids written into the upstream text? The renderer's tests can compare them on real revisions.
5. Does Quarto's `llms-txt` apply to book projects, and from which version [11][25]? Only matters if a project chooses that backend.
6. What do the figure-density thresholds look like after calibration on real chapters, and do readers want the detail layer in print at all?
7. How should a quote selector be repaired when a source is re-fetched and has changed? The W3C model defines selectors, not repair [6].
8. Print quality of the three PDF routes (CSS paged media, Typst, LaTeX) on image-heavy pages: no direct comparison was found.
9. Not researched by any report: licensing of source text stored for quote checks, GitHub API limits under many agents, accessibility of the PDF beyond alternative text.

## Appendix: reference check (2026-12-09)

Sources were opened by address, with no searches. "Holds" means the claim was read on the page or in the abstract.

| Reference | Claim checked | Result |
|---|---|---|
| Claude Code: subagents | Location precedence; `skills:` preload, missing skill skipped; plugin agents ignore three fields; memory scopes and the 200-line or 25 KB limit; nesting of three layers; unknown front-matter keys ignored; 15,000-token warning; `Agent(name)` deny rule | Holds. The page does not say how preload names resolve. |
| Claude Code: skills | Precedence; plugin namespacing; `paths`, `disable-model-invocation`, `user-invocable`, `context: fork`; commands merged into skills; 500-line guidance | Holds (500 lines is a tip, not a limit). |
| Claude Code: plugins, manifest, components, dependencies, marketplace | Plugin contents; no `CLAUDE.md` at the root; `userConfig` and `${user_config.KEY}` in skill and agent content; version pin; `<plugin>--v<version>` tags; "conflicting version requirements"; source types and `ref`/`sha` | Holds. Added: a plugin with a top-level `bin/` folder is not installed on two other Claude surfaces. |
| Claude Code: plugin evals | Three runs with and three without; `WITH`, `W/OUT`, `Δ`; grader types | Holds. Added: each run loads only the plugin under test. |
| Claude Code: memory | Concatenation; arbitrary choice on contradiction; four import hops; `AGENTS.md` read only when no `CLAUDE.md`; 200-line target; `/doctor prompt-audit` | Holds. |
| Claude Code: hooks | `SubagentStart` can add context to a subagent, matched by plugin-scoped name | Holds. Not cited by the theme reports; found during the check. |
| Zhou et al., hard forks | 15,306 hard forks; 16.18% of those with an active upstream ever synchronize or merge | Holds (read in the paper's text). |
| Kustomize glossary; DEP-3; Copier; cruft | Definitions; header fields; regenerate and re-apply; `cruft check` exit code | Hold. |
| ACE | "Context collapse"; "brevity bias"; structured incremental updates; +10.6% on agents | Holds. The abstract does not use the word "delta". |
| Darwin Gödel Machine | Traceable lineage; bypass of hallucination detection; "more frequent when checks were not hidden" | Lineage holds (section 5). The bypass holds through press coverage quoting the paper. The comparison of hidden and visible checks does not hold: the coverage says the functions were hidden. Corrected in the text. |
| Chen et al. | Behaviour of the "same" service changes | Holds. |
| Anthropic, multi-agent system | About 15 times the tokens of chat | Holds. |
| Quarto: profiles, conditional content, Typst, books, licence, includes, callouts, layout | As cited in section 2 and 3 | Hold. `when-profile` is documented on the profiles page, not the conditional-content page. Release sizes re-measured: 131 to 226 MB for 1.11.9 (an earlier measurement gave 139 to 237 MB for another version). |
| Quarto: output for LLMs | `llms-txt: true`, per-page `.llms.md`, conditional format | Holds for websites. The page says nothing about books, a version, or `llms-full.txt`. |
| llms.txt proposal | Format; author; date | Holds. `llms-full.txt` is not on the page. |
| DITA 1.3 | Profiling; default include; any exclude wins | Holds. The page lists `audience`, `deliveryTarget`, `otherprops`, `platform` and `props`; it does not list `product`. |
| Typst, Pandoc, WeasyPrint, Python-Markdown, Graphviz, Matplotlib licences | As cited | Hold. Graphviz and Matplotlib licences, left open by the visual report, are now filled in. Typst binaries re-measured: 13 to 21 MB. |
| Cromley and Chen 2025 | g = 0.37; 181 studies; decline per year; two boundary conditions | Holds. |
| Schroeder and Cenkci 2018; Ginns 2006 | g = 0.63 over 58 comparisons; d = 0.85 | Not verified: both are paywalled and no abstract was reachable. The numbers are dropped from this synthesis; the direction is confirmed by the authors' 2020 review. |
| Kalyuga et al. 2003; Larkin and Simon 1987 | Expertise reversal; organization by location | Hold (abstracts). The sentence quoted in the visual report about "an arbitrary diagram" is from the paper's body and was not re-read. |
| NN/g, F-pattern | Default pattern for unformatted text; remedies; study sizes; mobile | Holds. |
| Assertion-evidence studies | 79% against 69% (2006); two groups of 55 and 56 (2011) | The 2011 study holds. The 2006 page returned HTTP 403; its percentages are dropped. |
| Distill hiatus | Burnout; "20 to 80 volunteer hours" per article | Burnout holds. The figure on the page is "50 or more hours". Corrected. |
| MermaidSeqBench | 132 samples; models make syntax and structure errors | The size holds. The abstract says "significant capability gaps", not error types. Reworded. |
| W3C Web Annotation; CSL-JSON; lychee; Vale; AGENTS.md; Manubot; GitHub issue forms | As cited | Hold. |
| Rao et al.; DeepTRACE; STORM; DeepHalluBench; ReportBench | Rates and findings | Hold at abstract level. DeepHalluBench's abstract speaks of errors that accumulate and propagate; it does not single out the planning stage. |
| Newsroom fact-checking guide | Every statement of fact checked | The page returned HTTP 403. Dropped as a source; the design does not rest on it. |
| Not re-opened | The note-practice pages (Zettelkasten, evergreen notes, Obsidian, Quartz), platform import pages, the remaining agent-framework and overlay-analogue pages (Hugo, Jekyll, Nix, CSS layers, git submodule and subtree, DSPy, Reflexion, Voyager, TextGrad, AutoGen, CrewAI, LangGraph, OpenAI Agents SDK) | Used only as background. No recommendation rests on a number from them. |

### Second check (adversarial review, same day)

| Reference | Claim checked | Result |
|---|---|---|
| Claude Code: subagents | What a subagent loads; `memory` adds tools; front-matter hooks; `isolation`; ignored plugin fields | A subagent loads the project's `CLAUDE.md` hierarchy, rules and `AGENTS.md`; `memory` adds Read, Write and Edit that work outside the memory directory; project agents may carry scoped hooks; plugin agents also ignore `initialPrompt`; `isolation: worktree` branches from the default branch. Each changed a decision: ADR 0001 (memory is not inert; procedure text can still meet a contradicting rule) and ADR 0004 (the verifier's tools). |
| Claude Code: skills | Precedence between personal and project skills; forked skills; shell placeholders | Personal skills outrank project skills of the same name; `context: fork` with `agent:` runs a skill as a named subagent; shell placeholders run before the text is sent. Added option F to ADR 0001 and the name prefix to ADR 0002. |
| Claude Code: plugins | Install scopes; cloud sessions | A project-scope plugin is still installed by each collaborator, and a cloud session does not load plugins from local settings. With the hook and namespace findings, this reversed "plugin now" in ADR 0002. |
| Claude Code: hooks | Does a tool hook know the calling subagent? | Yes: `agent_id` and `agent_type` are in the input of tool events fired inside a subagent. Front-matter hooks of a project agent wait for the workspace trust dialog, which `-p` does not accept. |
| Claude Code: memory | Imports and context cost | Imported files load with the file that imports them and do not reduce its context cost. Corrected a revisit rule in ADR 0004. |
| Cromley and Chen 2025 | "Moderated by every factor"; "short lab lessons" | All nine moderators significant: holds. The abstract says nothing about lesson length or setting: the "lab lessons" remark was a judgment and is now marked as one. |
| Distill hiatus | "The best-known venue" | The page does not say so. Reworded. |
| Zhou et al.; DeepTRACE; Rao et al.; The Register on the Darwin Gödel Machine | 16.18%; 40 to 80%; 3 to 13%, 5 to 18%, under 1%; hidden checks | Hold. The hard-fork figure concerns whole projects and is now labelled an analogy. |
| GitHub issue forms | Public preview; labels must exist | Holds. |
| Assertion-evidence study (2011) | 111 students | The abstract page now returns HTTP 403; kept on the first check's reading. |

## REFERENCES

[1] Anthropic. Plugins overview. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/plugins](https://code.claude.com/docs/en/plugins)

[2] Zhou S, Vasilescu B, Kästner C. How has forking changed in the last 20 years? A study of hard forks on GitHub. ICSE 2020. [cs.cmu.edu/~shuruiz/paper/icse20-hardfork.pdf](https://www.cs.cmu.edu/~shuruiz/paper/icse20-hardfork.pdf)

[3] Anthropic. Create custom subagents. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/sub-agents](https://code.claude.com/docs/en/sub-agents)

[4] Anthropic. How we built our multi-agent research system. 2025-06-13. [anthropic.com/engineering](https://www.anthropic.com/engineering/multi-agent-research-system)

[5] citeproc-js. CSL-JSON markup. [citeproc-js.readthedocs.io](https://citeproc-js.readthedocs.io/en/latest/csl-json/markup.html)

[6] W3C. Web Annotation Data Model. W3C Recommendation, 2017-02-23. [w3.org/TR/annotation-model](https://www.w3.org/TR/annotation-model/)

[7] OASIS. DITA 1.3 part 1: conditional processing (profiling). [docs.oasis-open.org](https://docs.oasis-open.org/dita/dita/v1.3/os/part1-base/archSpec/base/condproc.html)

[8] OASIS. DITA 1.3 part 1: filtering. [docs.oasis-open.org](https://docs.oasis-open.org/dita/dita/v1.3/os/part1-base/archSpec/base/filtering.html)

[9] quarto-dev/quarto-cli. Release v1.11.9 (asset sizes read from the GitHub API on 2026-12-09). [github.com/quarto-dev/quarto-cli](https://github.com/quarto-dev/quarto-cli/releases/tag/v1.11.9)

[10] Quarto. Project profiles. [quarto.org](https://quarto.org/docs/projects/profiles.html)

[11] Quarto. Output for LLMs (llms-txt). [quarto.org](https://quarto.org/docs/websites/website-llms.html)

[12] Venkit PN, Laban P, Zhou Y, Huang KH, Mao Y, Wu CS. DeepTRACE: auditing deep research AI systems for tracking reliability across citations and evidence. 2025. [arXiv:2509.04499](https://arxiv.org/abs/2509.04499) (abstract read)

[13] Rao D, Wong E, Callison-Burch C. Detecting and correcting reference hallucinations in commercial LLMs and deep research agents. 2026. [arXiv:2604.03173](https://arxiv.org/abs/2604.03173) (abstract read)

[14] In-house. README of article, the write-once publish-and-syndicate package. [github.com/thorwhalen/article](https://github.com/thorwhalen/article)

[15] In-house. Design note of penult, the per-essay idea-to-draft loop. 2026-11-06. [github.com/thorwhalen/penult](https://github.com/thorwhalen/penult/blob/main/misc/docs/design.md)

[16] In-house. Self-growing agent organisations: assess, then train or hire, then act (research report, equerry package). 2026-11. [github.com/addaix/equerry](https://github.com/addaix/equerry/blob/main/docs/research/self-growing-agent-organisations.md)

[17] In-house. Reusing skills as subagents: research briefing (opsward package). 2026-10-19. [github.com/addaix/opsward](https://github.com/addaix/opsward/blob/main/misc/docs/research/skills_as_subagents_briefing.md)

[18] In-house. ADR-0001: Native issue statuses carry the live claim; labels keep who and why (ge package). 2026-11-26. [github.com/addaix/ge](https://github.com/addaix/ge/blob/main/docs/decisions/0001-native-issue-statuses.md)

[19] Zettelkasten.de. Introduction to the Zettelkasten method. [zettelkasten.de/introduction](https://zettelkasten.de/introduction/) (cited from the notes theme report; not re-opened in the check)

[20] Matuschak A. Evergreen notes. [notes.andymatuschak.org](https://notes.andymatuschak.org/Evergreen_notes) (cited from the notes theme report; not re-opened in the check)

[21] Quarto. Includes. [quarto.org](https://quarto.org/docs/authoring/includes.html)

[22] lycheeverse/lychee. README (Apache-2.0 or MIT). [github.com/lycheeverse/lychee](https://github.com/lycheeverse/lychee)

[23] Howard J. The /llms.txt file (proposal). 2024-09-03. [llmstxt.org](https://llmstxt.org/)

[24] Quarto. Conditional content. [quarto.org](https://quarto.org/docs/authoring/conditional.html)

[25] Bioconductor. BiocBook demo, chapter 5: serving the book to AI assistants (secondary source on Quarto 1.11 and books). [bioconductor.org](https://bioconductor.org/books/release/BiocBookDemo/pages/Chapter-5.html)

[26] Quarto. License. [quarto.org/license.html](https://quarto.org/license.html)

[27] typst/typst. Repository (Apache-2.0) and release v0.15.1 (asset sizes read from the GitHub API on 2026-12-09). [github.com/typst/typst](https://github.com/typst/typst)

[28] jgm/pandoc. Repository (GPL-2.0, licence read from the GitHub API on 2026-12-09). [github.com/jgm/pandoc](https://github.com/jgm/pandoc)

[29] Pandoc. Lua filters. [pandoc.org/lua-filters.html](https://pandoc.org/lua-filters.html)

[30] Kozea/WeasyPrint. Repository (BSD-3-Clause, licence read from the GitHub API on 2026-12-09). [github.com/Kozea/WeasyPrint](https://github.com/Kozea/WeasyPrint)

[31] Python-Markdown/markdown. Repository (BSD-3-Clause, licence read from the GitHub API on 2026-12-09). [github.com/Python-Markdown/markdown](https://github.com/Python-Markdown/markdown)

[32] Cromley JG, Chen R. A meta-analysis of Richard Mayer's multimedia learning research: searching for boundary conditions of design principles across multiple media types. Educational Research Review 2025;49:100730. [par.nsf.gov/biblio/10637927](https://par.nsf.gov/biblio/10637927)

[33] Schroeder NL, Cenkci AT. Spatial contiguity and spatial split-attention effects in multimedia learning environments: a meta-analysis. Educational Psychology Review 2018. [doi:10.1007/s10648-018-9435-9](https://doi.org/10.1007/s10648-018-9435-9) (paywalled; bibliographic record confirmed, effect size not re-read)

[34] Schroeder NL, Cenkci AT. Do measures of cognitive load explain the spatial split-attention principle in multimedia learning environments? A systematic review. Journal of Educational Psychology 2020. [doi:10.1037/edu0000372](https://doi.org/10.1037/edu0000372) (abstract read)

[35] Kalyuga S, Ayres P, Chandler P, Sweller J. The expertise reversal effect. Educational Psychologist 2003;38(1):23-31. [doi:10.1207/S15326985EP3801_4](https://doi.org/10.1207/S15326985EP3801_4) (abstract read)

[36] Larkin JH, Simon HA. Why a diagram is (sometimes) worth ten thousand words. Cognitive Science 1987;11(1):65-99. [doi:10.1111/j.1551-6708.1987.tb00863.x](https://doi.org/10.1111/j.1551-6708.1987.tb00863.x) (abstract read)

[37] Pernice K. F-shaped pattern of reading on the web: misunderstood, but still relevant (even on mobile). Nielsen Norman Group, 2017-11-12. [nngroup.com](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/)

[38] Garner JK, Alley M, Sawarynski LE, Wolfe KL, Zappe SE. Assertion-evidence slides appear to lead to better comprehension and recall of more complex concepts. ASEE Annual Conference 2011. [pure.psu.edu](https://pure.psu.edu/en/publications/assertion-evidence-slides-appear-to-lead-to-better-comprehension--2/) (abstract read)

[39] Distill editorial team. Distill hiatus. 2021. [distill.pub/2021/distill-hiatus](https://distill.pub/2021/distill-hiatus/)

[40] Graphviz. License (Eclipse Public License 2.0). [graphviz.org/license](https://graphviz.org/license/)

[41] Matplotlib. License (BSD-compatible, based on the PSF licence). [matplotlib.org](https://matplotlib.org/stable/project/license.html)

[42] Shbita B, Ahmed F, DeLuca C. MermaidSeqBench: an evaluation benchmark for NL-to-Mermaid sequence diagram generation. 2025. [arXiv:2511.14967](https://arxiv.org/abs/2511.14967)

[43] Quarto. Callouts. [quarto.org](https://quarto.org/docs/authoring/callouts.html)

[44] Quarto. Article layout (margin content). [quarto.org](https://quarto.org/docs/authoring/article-layout.html)

[45] GitHub Docs. Syntax for issue forms. [docs.github.com](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms)

[46] AGENTS.md. A README for agents (stewarded by the Agentic AI Foundation under the Linux Foundation). [agents.md](https://agents.md/)

[47] Anthropic. How Claude remembers your project (CLAUDE.md, AGENTS.md, rules, imports). Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/memory](https://code.claude.com/docs/en/memory)

[48] Vale. Documentation (MIT). [docs.vale.sh](https://docs.vale.sh/)

[49] Zhan Y, Fan T, Huang L, Guo Z, Huang C. Why your deep research agent fails? On hallucination evaluation in full research trajectory. 2026. [arXiv:2601.22984](https://arxiv.org/abs/2601.22984) (abstract read)

[50] Li M, Zeng Y, Cheng Z, Ma C, Jia K. ReportBench: evaluating deep research agents via academic survey tasks. 2025. [arXiv:2508.15804](https://arxiv.org/abs/2508.15804) (abstract read)

[51] Shao Y, Jiang Y, Kanell TA, Xu P, Khattab O, Lam MS. Assisting in writing Wikipedia-like articles from scratch with large language models (STORM). 2024. [arXiv:2402.14207](https://arxiv.org/abs/2402.14207) (abstract read)

[52] Manubot. Rootstock: a template manuscript. [github.com/manubot/rootstock](https://github.com/manubot/rootstock)

[53] Anthropic. Add components to a plugin. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/plugins/components](https://code.claude.com/docs/en/plugins/components)

[54] Anthropic. Hooks reference (SubagentStart, PreToolUse). Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/hooks](https://code.claude.com/docs/en/hooks)

[55] Anthropic. Extend Claude with skills. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills)

[56] Kubernetes SIG CLI. Kustomize glossary (base, overlay, patch, variant). [kubectl.docs.kubernetes.io](https://kubectl.docs.kubernetes.io/references/kustomize/glossary/)

[57] Debian. DEP-3: Patch Tagging Guidelines (state: accepted). [dep-team.pages.debian.net/deps/dep3](https://dep-team.pages.debian.net/deps/dep3/)

[58] Copier. Updating a project. [copier.readthedocs.io](https://copier.readthedocs.io/en/stable/updating/)

[59] cruft. Documentation. [cruft.github.io/cruft](https://cruft.github.io/cruft/)

[60] Zhang Q, Hu C, Upasani S, et al. Agentic Context Engineering: evolving contexts for self-improving language models. 2025. [arXiv:2510.04618](https://arxiv.org/abs/2510.04618)

[61] Zhang J, Hu S, Lu C, Lange R, Clune J. Darwin Gödel Machine: open-ended evolution of self-improving agents. 2025. [arXiv:2505.22954](https://arxiv.org/abs/2505.22954) (section 5 read; the hallucination case study in appendix H was not reachable and is cited through the next reference)

[62] The Register. Boffins found self-improving AI sometimes cheated. 2025-06-02. [theregister.com](https://www.theregister.com/2025/06/02/self_improving_ai_cheat/)

[63] Chen L, Zaharia M, Zou J. How is ChatGPT's behavior changing over time? 2023. [arXiv:2307.09009](https://arxiv.org/abs/2307.09009)

[64] Anthropic. Test plugins with evals. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/plugin-evals](https://code.claude.com/docs/en/plugin-evals)
