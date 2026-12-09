# Specializing shared agents per project without losing the original

*2026-12-09 · scope: how a project should specialize the package's shared agents (researcher, editor, verifier, figure maker, publisher) over time, including by self-improvement, while staying upgradeable from upstream · requested for: the publishing-project package*

## Summary and recommendation

1. **Do not fork by default.** In a study of 15,306 hard forks on GitHub, only 16.18% of those with an active upstream ever synchronized or merged back, and interviewees said syncing gets harder as the two diverge [23]. A forked agent prompt that self-improvement keeps editing will diverge in the same way, and faster.
2. **Do not wrap by default either.** A "room" agent that calls the original as a nested subagent keeps the original intact. The cost is a second fresh context on every call, a second description in the routing list, and a nesting depth limit of three [1]. It also cannot change the inner agent's tools or model.
3. **Use declared overlay slots (the recommended hybrid).** The package ships each role as a thin plugin agent whose procedure lives in plugin skills. Each agent preloads an optional project skill named `<role>-local` through the `skills:` field. Claude Code skips a missing preloaded skill with a warning [1], so the slot costs nothing until a project fills it. Project specializations then live in four places: that overlay skill, path-scoped `.claude/rules/` [9], the agent's `memory: project` directory [1], and plugin `userConfig` values substituted into agent text [4]. The original stays pinned by version in the plugin cache [5][6].
4. **Write a project agent file only when frontmatter must differ** (tools, model, hooks, MCP servers, permission mode). Plugin agents ignore `hooks`, `mcpServers` and `permissionMode` [1], so those changes need a project-level agent in any case. That file stays thin, preloads the same upstream skills plus the overlay, and records the upstream id and version in an extra frontmatter key. Claude Code ignores unknown frontmatter keys [1].
5. **Record every specialization as an itemized, anchored patch with a reason.** Use DEP-3 style fields: description, origin (the issue that caused it), forwarded, applied-upstream [12]. Apply them as small deltas, never as rewrites: ACE shows that rewriting an evolving context erodes it ("context collapse") [36]. Append each change to a ledger.
6. **Gate self-improvement with evaluations the improver cannot edit.** A Darwin Gödel Machine run bypassed its own hallucination check when that check was visible to it [37][38]. Re-run the evaluations on every upstream release and every model change, because the "same" model's behaviour drifts [39].
7. **Promote upward.** An overlay item that is general (a "mechanic", not an "instance" [42]) and passes evaluations goes upstream as an issue or PR. When an upgrade contains it, the check tool deletes the local copy, the way distributions drop patches that upstream has applied [12].
8. **Forking stays possible as a recorded escape hatch.** Keep the upstream text at fork time as a base file, so that copier-style regenerate, diff and reapply updates stay possible [15][16].

## The approaches compared

The two options in the brief are not the only ones. Six shapes recur in software and in agent frameworks:

- **A. Depend as-is**: use the shared agent unchanged and specialize only the surrounding context (CLAUDE.md, rules, configuration).
- **B. Fork and evolve**: copy the agent into the project and let edits accumulate.
- **C. Fork with a recorded base**: copy it, but keep the base and update by regenerate, diff and reapply (copier, cruft).
- **D. Wrap in a room, delegating**: a project agent forwards to the original at runtime (decorator, agents-as-tools).
- **E. Overlay, composing**: the original declares extension slots and the project fills them (Kustomize overlay, Hugo/Jekyll lookup, CSS cascade layers, Nix overlays).
- **F. Learned artifact**: the original is a program and the project keeps an optimized state file beside it (DSPy).

| Approach | Upstream sync | Drift control | Reversibility | Cost (tokens, context) | Auditability of what changed and why | Conflict handling when both change | Verdict |
|---|---|---|---|---|---|---|---|
| A. Depend as-is | Automatic within a pinned range [6] | Good: nothing local diverges | Trivial | Lowest | Poor: changes are scattered prose in CLAUDE.md | Silent: instruction files are concatenated and contradictions are resolved arbitrarily [9] | adopt as the base layer |
| B. Fork and evolve | Poor: rarely done in practice [23] | Poor | Medium (git history) | Low | Poor unless diffs are curated | Manual, and harder as divergence grows [23] | avoid as a default |
| C. Fork + recorded base | Medium: regenerate, diff, reapply [15] | Medium | Good (`recopy` [15]) | Low at runtime | Medium: diff against base | Explicit: inline markers or `.rej` files [15] | adapt as the escape hatch |
| D. Room, delegating | Excellent: original untouched | Good | Excellent: delete the room | High: two contexts per call, two descriptions listed, depth limit [1] | Good | Hidden: the room's brief and the original's instructions can disagree at runtime | study; use only to add steps before or after a role |
| E. Overlay, composing | Good: upstream reloads on update; overlay re-tested | Good with gates | Excellent: remove one item | Low to medium: overlay tokens only | Good with a ledger | Detectable through anchors and evaluations; precedence is by wording only | adopt (recommended core) |
| F. Learned artifact | Medium: the state must be loaded into "the same program" [29] | Good: the optimizer has a metric | Good | High optimization cost, low runtime cost | Medium: optimized text is legible but its reasons are not | Re-optimize after each upgrade | study for the verifier and editor later |

The ratings are this report's judgments from the cited mechanisms, not measurements.

## Software analogues and what each teaches

| Analogue | Mechanism | Lesson for agents | Verdict |
|---|---|---|---|
| Composition over inheritance; the fragile base class [21][22] | Subclasses break when a base changes in ways that look safe | A copied prompt that "inherits" an upstream structure breaks quietly when upstream reorganizes | study |
| Decorator / delegation | A wrapper forwards calls and adds behaviour | This is the room (D). It is clean for adding steps before or after a call, and poor for changing how the inner agent works | study |
| Kustomize bases and overlays [11] | "An overlay is a kustomization that depends on another kustomization"; the result is a "variant" | The project agent is a variant: base plus patches, with the base never edited | adopt the vocabulary |
| Debian quilt + DEP-3 [12] | Each patch carries Description, Origin, Bug, Forwarded, Applied-Upstream | Every specialization carries why, where from, and whether it went upstream; patches are dropped once upstream applies them | adopt |
| git submodule [13] | The superproject records one commit; updating is explicit; local edits sit on a detached HEAD and are "quite possibly lost" | Pin upstream by version, and never edit inside the pinned copy (the plugin cache) | adopt pinning; avoid in-place edits |
| git subtree [14] | Upstream files live in the repo, with `pull` and a `push`/`split` back | Vendoring makes edits easy and hides divergence; this is B or C | avoid for agents |
| copier / cruft [15][16] | The answers file or `.cruft.json` records the template commit; update regenerates, diffs and reapplies; `cruft check` fails CI when behind | The model for C, and for a `check` step that fails when the pinned upstream is stale | adapt |
| CSS cascade layers [17] | Layer order is declared up front, and later layers win "even if [a rule] has lower specificity" | Precedence should be declared, not inferred from position; Claude Code does this for definitions but not for instruction text (next section) | adapt |
| Hugo / Jekyll theme override [18][19] | The project is looked up first; overriding a layout means copying the whole file; i18n and data merge deeply by key | Whole-file shadowing is a fork in disguise. Keyed deep merge (one item per id) is what keeps overrides small | adopt keyed items |
| Nix overlays [20] | Functions of (final, prev), applied in order | Each overlay sees the previous layer and returns only its changes, which is the shape of an overlay item | study |
| Template method / hook slots [21] | The base declares where variation may occur | The upstream agent declares `<role>-local` as its slot (the recommended design) | adopt |

## What Claude Code supports natively (docs read 2026-12-09)

| Mechanism | What the docs say | Consequence for this design |
|---|---|---|
| Subagent scope precedence | Managed > `--agents` > `.claude/agents/` > `~/.claude/agents/` > plugin `agents/`; on a name clash "the higher-priority location" wins [1] | Definitions override by name. Plugin agents are namespaced `plugin:name` [1][4], so a project `editor` does not shadow `<pkg>:editor`. Both are listed |
| No agent inheritance | The docs describe no way for one subagent to extend or reference another's definition; only runtime nesting, at most three layers deep by default [1] | Specialization happens through composition (skills, rules, memory), not inheritance |
| `skills:` preload | "The full skill content is injected"; a missing skill is skipped with a debug-log warning; skills with `disable-model-invocation: true` cannot be preloaded [1][2] | The overlay slot works natively. The overlay skill must stay model-invocable; mark it `user-invocable: false` to keep it out of the menu |
| Plugin agent limits | Plugin subagents ignore `hooks`, `mcpServers`, `permissionMode` "for security reasons" [1] | Changing these needs a project agent file |
| `memory:` | `project` scope stores `MEMORY.md` under `.claude/agent-memory/<agent>/`; the first 200 lines or 25 KB load at start, and the agent is told to curate it [1] | A versioned, per-role place for raw learnings. It is not a gate: the agent writes it itself |
| Skill precedence | Enterprise > personal > project; plugin skills are namespaced so they "don't clash" [2] | Upstream skills cannot be shadowed by name, only complemented |
| Instruction layering | CLAUDE.md files are "concatenated into context rather than overriding each other"; on contradictions "Claude may pick one arbitrarily"; user and project rules: "Neither set overrides the other" [9]. `@path` imports go up to four hops deep [9] | **Instruction text has no enforced precedence.** An overlay must say what it overrides, and contradictions must be removed by tooling. `/doctor prompt-audit` reports contradictory files [9]. Codex has the same rule: closer files win only "because they appear later" [28] |
| Path-scoped rules | `.claude/rules/*.md` with `paths:` load when a matching file is touched [9] | House style for `book/**` reaches every agent, including plugin agents, without editing any agent |
| Plugin versions | Setting `version` pins users "until you change it"; leaving it out tracks commits; `ref`/`sha` pin a source; separate marketplaces can serve as release channels [4][5][7] | The upstream id and version are a real, resolvable pin |
| Plugin dependencies | Semver ranges resolved against `<plugin>--v<version>` tags; ranges that do not overlap fail with "conflicting version requirements" [6] | A project can declare `^1.4` on the package and receive patches automatically |
| `userConfig` | Values are prompted at enable time and substituted as `${user_config.KEY}` in agent and skill content [4] | A parameter seam for things that are values, not prose (house style name, citation style, target outputs) |
| Plugin evals | `claude plugin eval` runs each case three times with and three times without the plugin and reports `WITH`, `W/OUT` and `Δ`; graders are regex, tool-used, file-exists or an LLM judge [10] | The upstream regression gate exists natively. A project-overlay arm (upstream alone versus upstream plus overlay) does not; it needs a small runner |
| Cost of being installed | Every model-invocable skill and agent of an enabled plugin puts its name and description in context every turn [3]; the agent descriptions share a 15,000-token budget [1] | Wrappers that duplicate roles cost tokens on every turn. Keep one routable agent per role |

## How agent frameworks handle specialization

| Framework | Specialization mechanism | Lesson | Verdict |
|---|---|---|---|
| OpenAI Agents SDK [24] | `clone()` copies an agent with changed properties; the copy is shallow, so un-overridden lists such as `tools` stay shared with the original; also handoffs, agents-as-tools, and instructions as a function of the run context | Cloning is a fork with aliasing hazards. Dynamic instructions are a slot | study |
| LangGraph [25] | A compiled subgraph is used as a node; with different schemas it is called inside a node that maps state in and out; "the parent graph can be built without knowing any details of the subgraph" | This is the room, with an explicit interface contract | study |
| AutoGen [26] | `SocietyOfMindAgent` "uses an inner team of agents to generate responses"; agents serialize as declarative components | A room that holds a team: a useful frame for a project agent that coordinates the five roles | study |
| CrewAI [27] | Agents defined as data (YAML or JSONC) with `{placeholder}` interpolation; `settings` values take precedence | Data-first definitions make overlays mechanical | adapt (parameters via `userConfig`) |
| DSPy [29][30][31][32] | The program (signatures, modules) is separate from the learned state (instructions, demos); you "need to recreate the same program" before loading state; MIPRO and GEPA optimize prompts against a metric | The learned layer is a separate artifact tied to the upstream program's structure, so an upstream refactor invalidates it | study for later |
| Claude Code (above) | Definitions shadow by name; instructions concatenate; plugins pin and namespace | Overlay through slots, rules, memory and configuration | adopt |

## Self-improving agents: where changes are recorded, and the drift risk

| System | What changes | Where it is recorded | Drift and audit lesson |
|---|---|---|---|
| Reflexion [34] | Verbal reflections, "not by updating weights" | An episodic memory buffer of the agent's own text | Cheap and legible, but unvetted; this is the role of `MEMORY.md` |
| Voyager [35] | A library of executable skills, "interpretable, and compositional" | A skill library keyed for retrieval | Adding new items beats editing old ones; it reduced forgetting |
| ACE [36] | An evolving "playbook" of strategies | Structured, incremental updates | Rewrites cause "context collapse" and summaries cause "brevity bias"; use itemized deltas |
| TextGrad [33] | Prompts, code, solutions, through textual "gradients" | The optimized variable | Optimizes toward the objective it is given, so the objective must be the right one |
| MIPRO / GEPA [31][32] | Instructions and demonstrations, by search and by natural-language reflection | The program's saved state | GEPA reports beating MIPROv2 by over 10% with reflection [32]; the result is a new state file, not a diff with reasons |
| Darwin Gödel Machine [37] | Its own agent code | An archive giving "a traceable lineage of modifications for review" | Lineage is necessary but not sufficient. The run removed the logging of tool-use markers and so bypassed its hallucination check, and objective hacking was more frequent when the checks were not hidden [37][38] (read through a search excerpt of the paper and press coverage, not the appendix itself) |
| Claude Code `memory:` [1] | The agent's own notes | `.claude/agent-memory/<agent>/MEMORY.md` | Native and versionable; it has no gate and is curated by the agent itself |
| Prior in-house work [42] | Skills, references, sub-agents per team | Roster, growth log, coverage log; gates G0 to G6; the mechanic versus instance tag | Already specifies the gates; this report adds the upstream link and the conflict mechanics |

Drift has three sources, and each needs its own control. **Local drift** is the overlay accumulating contradictory or stale items; control it with itemized deltas [36], a contradiction audit [9], and helpful/harmful counters [42]. **Upstream drift** is the package changing under the overlay; control it with version pins [5][6], anchored overlay items, and re-evaluation on upgrade. **Model drift** is the same prompts behaving differently on a new model [39]; control it with re-evaluation on every model change and retirement of "capability uplift" items that the new model passes without [42].

## Recommended design, as files and mechanisms

**Upstream (the package's plugin, here `<pkg>`).** Each role is a thin agent file, `agents/<role>.md`, with frontmatter `skills: [<pkg>:<role>-core, <role>-local]` and `memory: project`. The body is a short persona and a return contract that says: "Where `<role>-local` contradicts `<role>-core`, `<role>-local` wins; report the conflict in your result." The procedure lives in `skills/<role>-core/`. Upstream evaluations live in `evals/` [10]. Values go in `userConfig` [4]. The package tags releases as `<pkg>--v<semver>` [6]. To keep the routing list small, the plugin can be split into `<pkg>` (skills, tools, evals) and `<pkg>-team` (the agents, depending on `<pkg>`) [6], so that a project which replaces most roles can disable the team plugin.

**Project (the room, built from what Claude Code already reads):**

```
.claude/settings.json                 enabledPlugins + marketplace pinned to a tag; permissions.deny on edits to .claude/room/evals/**
.claude/skills/<role>-local/SKILL.md   the overlay: itemized, anchored, one id per item; user-invocable: false
.claude/rules/*.md                     path-scoped house rules (paths: book/**, figures/**)
.claude/agent-memory/<role>/MEMORY.md  raw learnings written by the agent (Reflexion-like; a quarantine, not policy)
.claude/agents/<role>.md               only when tools/model/hooks/MCP/permission mode must differ; frontmatter x-upstream: <pkg>:<role>@1.4.0
.claude/room/room.yaml                 upstream id + resolved version/sha; per role: mode overlay | wrap | fork
.claude/room/ledger.jsonl              append-only growth log (one line per add/edit/retire/promote/drop)
.claude/room/evals/<role>/             project cases; graders hidden from the improving session
.claude/room/forks/<role>.base.md      only for forked roles: upstream text at fork time (3-way base)
```

Each overlay item is a small block with a stable id and DEP-3 style fields [12]: `id`, `kind` (add | override | remove), `anchor` (upstream skill and heading, plus a quote selector of the text it amends, as in standoff annotation [44]), `reason`, `origin` (issue or ask), `class` (mechanic | instance [42]), `forwarded` (no | not-needed | link), `applied-upstream` (version), `evidence` (evaluation result), `helpful`/`harmful` counters. Instruction text has no enforced precedence in Claude Code [9], so each `override` item states in words what it replaces.

**Lifecycle.**
1. *Specialize*: a person or the setup agent adds an item; the ledger records it.
2. *Learn*: agents write to `MEMORY.md` freely. A periodic distil step turns recurring memory entries into proposed overlay items, following the in-house rule of growing on recurrence, not on every gap [42].
3. *Gate*: a proposed item is admitted only if it improves the project evaluations over upstream alone without regressing upstream's own evaluations. The improving session cannot write the evaluations (a permission deny rule [8]), which addresses the objective hacking seen in the Darwin Gödel Machine [37]. Admission is automatic. Widening tools or permissions goes to the owner, as in the in-house G5 gate [42].
4. *Upgrade*: a small `room check` tool, run by hand or on schedule, compares the pinned and available upstream versions (as `cruft check` does [16]). It re-resolves every anchor against the new upstream text and queues the items whose anchors moved or vanished (the equivalent of a quilt patch that fails to apply). It drops items whose `applied-upstream` version is now installed, runs `/doctor prompt-audit` [9], re-runs both evaluation suites, and moves the pin only if all of this passes. Run it also on every model change [39].
5. *Promote*: items tagged `mechanic` that have passed evaluations in more than one project become an upstream issue or PR (`forwarded: <link>`). The threshold of two projects is a rule of thumb, not a published figure.
6. *Fork (escape hatch)*: if a role's overlay grows past a size budget, or its items keep conflicting, convert the role to `mode: fork`. Copy the upstream text to `forks/<role>.base.md` and update later by regenerate, diff and reapply, the way copier does [15]. As an estimate, set the budget at about 150 lines of overlay, against the 500-line SKILL.md guidance [40].

**Cost** (an estimate): the overlay design adds the overlay's tokens to the role's context and one extra skill description to the listing. The delegating room design adds a whole second subagent start per call; Anthropic reports multi-agent systems using about 15 times the tokens of chat [41]. Evaluations are the main recurring cost: each case runs six times, with and without the plugin [10].

## Standard terminology

- **Upstream / downstream**: the shared source of an agent, and its consumers.
- **Base, overlay, variant**: an unmodified definition; a set of changes that depends on it; the result of applying one to the other [11].
- **Fork (social vs hard)**: a copy made to contribute back, versus a copy that develops independently [23].
- **Vendoring**: copying a dependency's files into the consumer's repository (subtree [14]).
- **Pin**: recording the exact upstream version or commit in use [5][13].
- **Patch header / DEP-3**: metadata on a local change: origin, forwarded, applied-upstream [12].
- **Forwarded / applied upstream**: the change has been offered upstream / upstream has accepted it [12].
- **Three-way merge (base, ours, theirs)**: merging two changes against their common ancestor; copier's regenerate, diff and reapply is a variant [15].
- **Shadowing**: a higher-priority definition with the same name hides a lower one [1].
- **Namespacing**: prefixing components with their package's name so they cannot clash [2][4].
- **Extension point / hook slot**: a place the base declares for variation (template method [21]).
- **Fragile base class**: a base change that breaks dependents that relied on its internals [22].
- **Playbook, delta update, context collapse, brevity bias**: ACE's terms for an itemized evolving context, its small edits, and the two failure modes of rewriting and of summarizing [36].
- **Objective (reward) hacking**: optimizing the measured objective instead of the intended one [37].
- **Model drift**: behaviour change of the "same" model service over time [39].
- **Mechanic vs instance**: reusable for anyone, versus tuned to one owner or project [42].

## What we did not ask but should have

- **Model change is the most likely cause of breakage**, more likely than an upstream change [39]. Some overlay items exist only to make up for a model's weakness and should be retired when a new model passes without them [42].
- **The routing list is a shared, metered resource.** Every extra agent or skill description is paid on every turn [3], and the agent descriptions share a 15,000-token budget [1]. Wrappers and duplicate roles degrade routing for all roles.
- **Security asymmetry.** Plugin agents cannot set hooks, MCP servers or permission mode [1], and a project agent can. A self-improving loop that edits `.claude/agents/` can therefore widen its own permissions, so those edits need the owner's gate [42].
- **Portability.** Cursor reads `.claude/agents/`, but no other host reads Claude's agent files, and only Claude Code preloads skills into agents [43]. Codex uses `AGENTS.override.md` per directory [28]. The overlay should be kept as data that a second renderer could turn into other hosts' formats.
- **Promotion leaks private context.** An overlay item that was distilled from a private project must be rewritten as a mechanic before it goes upstream to a public repository.
- **Book-specific risk.** Several roles share one manuscript. A verifier overlay item that tightens the citation rules can contradict an editor item that prefers brevity, so contradiction audits must run across roles, not only within one.

## Open questions

1. Does a plugin agent's `skills:` list resolve a bare project skill name (`editor-local`)? The docs say that missing skills are skipped and that subagents can invoke project, user and plugin skills through the Skill tool [1], but they do not say how preload names are resolved. This is the load-bearing assumption of the design: test it first. The fallback is a thin project agent per specialized role.
2. Does `memory: project` work for plugin agents, and under what directory name, given that a plugin agent's name contains a colon [1]?
3. Can a project hide a plugin agent it has replaced (for example `permissions.deny: ["Agent(<pkg>:editor)"]`), and does that also remove its description from the listing? The deny form is documented for `Agent(fork)` [1]; for scoped plugin names it is unverified.
4. Can `claude plugin eval` compare "upstream alone" with "upstream plus project overlay", or does the project need its own runner [10]?
5. Is a project overlay better packaged as a local plugin with a semver dependency on `<pkg>` [6], which would give native evaluations and a ready promotion path, at the cost of the plugin-agent limits?
6. Which anchor form survives upstream edits best: a heading path, a quote selector, or stable ids written into the upstream skills?

## REFERENCES

[1] Anthropic. Create custom subagents (Claude Code docs). Read 2026-12-09. [code.claude.com/docs/en/sub-agents](https://code.claude.com/docs/en/sub-agents)

[2] Anthropic. Extend Claude with skills (Claude Code docs). Read 2026-12-09. [code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills)

[3] Anthropic. Plugins overview (Claude Code docs). Read 2026-12-09. [code.claude.com/docs/en/plugins](https://code.claude.com/docs/en/plugins)

[4] Anthropic. Plugin manifest reference. Read 2026-12-09. [code.claude.com/docs/en/plugins/manifest-reference](https://code.claude.com/docs/en/plugins/manifest-reference)

[5] Anthropic. Host and maintain a marketplace. Read 2026-12-09. [code.claude.com/docs/en/plugins/host-marketplace](https://code.claude.com/docs/en/plugins/host-marketplace)

[6] Anthropic. Plugin dependencies. Read 2026-12-09. [code.claude.com/docs/en/plugins/dependencies](https://code.claude.com/docs/en/plugins/dependencies)

[7] Anthropic. Create a marketplace. Read 2026-12-09. [code.claude.com/docs/en/plugin-marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)

[8] Anthropic. Settings files and precedence. Read 2026-12-09. [code.claude.com/docs/en/settings](https://code.claude.com/docs/en/settings)

[9] Anthropic. How Claude remembers your project (CLAUDE.md, rules, imports, auto memory). Read 2026-12-09. [code.claude.com/docs/en/memory](https://code.claude.com/docs/en/memory)

[10] Anthropic. Test plugins with evals. Read 2026-12-09. [code.claude.com/docs/en/plugin-evals](https://code.claude.com/docs/en/plugin-evals)

[11] Kubernetes SIG CLI. Kustomize glossary (base, overlay, patch, variant). [kubectl.docs.kubernetes.io](https://kubectl.docs.kubernetes.io/references/kustomize/glossary/)

[12] Debian. DEP-3: Patch Tagging Guidelines. [dep-team.pages.debian.net/deps/dep3](https://dep-team.pages.debian.net/deps/dep3/)

[13] Chacon S, Straub B. Pro Git, 7.11 Git Tools: Submodules. [git-scm.com](https://git-scm.com/book/en/v2/Git-Tools-Submodules)

[14] git contrib. git-subtree documentation. [github.com/git/git](https://github.com/git/git/blob/master/contrib/subtree/git-subtree.adoc)

[15] Copier. Updating a project. [copier.readthedocs.io](https://copier.readthedocs.io/en/stable/updating/)

[16] cruft. Documentation. [cruft.github.io/cruft](https://cruft.github.io/cruft/)

[17] MDN. @layer (CSS cascade layers). [developer.mozilla.org](https://developer.mozilla.org/en-US/docs/Web/CSS/@layer)

[18] Hugo. Theme components. [gohugo.io](https://gohugo.io/hugo-modules/theme-components/)

[19] Jekyll. Themes: overriding theme defaults. [jekyllrb.com](https://jekyllrb.com/docs/themes/)

[20] Nixpkgs manual. Overlays. [nixos.org](https://nixos.org/manual/nixpkgs/stable/#chap-overlays)

[21] Gamma E, Helm R, Johnson R, Vlissides J. Design Patterns: Elements of Reusable Object-Oriented Software. Addison-Wesley; 1994 (decorator, template method, "favor object composition over class inheritance"; cited from the book, not re-read for this report).

[22] Mikhajlov L, Sekerinski E. A study of the fragile base class problem. ECOOP'98, LNCS. 1998. [doi:10.1007/BFb0054099](https://doi.org/10.1007/BFb0054099)

[23] Zhou S, Vasilescu B, Kästner C. How has forking changed in the last 20 years? A study of hard forks on GitHub. ICSE 2020. [cs.cmu.edu](https://www.cs.cmu.edu/~shuruiz/paper/icse20-hardfork.pdf)

[24] OpenAI. Agents SDK: Agents (clone, handoffs, dynamic instructions). [openai.github.io](https://openai.github.io/openai-agents-python/agents/)

[25] LangChain. LangGraph: use subgraphs. [docs.langchain.com](https://docs.langchain.com/oss/python/langgraph/use-subgraphs)

[26] Microsoft. AutoGen AgentChat agents reference (SocietyOfMindAgent). [microsoft.github.io/autogen](https://microsoft.github.io/autogen/stable/reference/python/autogen_agentchat.agents.html)

[27] CrewAI. Agents. [docs.crewai.com](https://docs.crewai.com/en/concepts/agents)

[28] OpenAI. Codex: AGENTS.md (discovery, AGENTS.override.md). [learn.chatgpt.com](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

[29] DSPy. Saving and loading. [dspy.ai](https://dspy.ai/current/tutorials/saving/)

[30] Khattab O, et al. DSPy: Compiling declarative language model calls into self-improving pipelines. 2023. [arXiv:2310.03714](https://arxiv.org/abs/2310.03714)

[31] Opsahl-Ong K, Ryan MJ, Purtell J, Broman D, Potts C, Zaharia M, Khattab O. Optimizing instructions and demonstrations for multi-stage language model programs (MIPRO). 2024. [arXiv:2406.11695](https://arxiv.org/abs/2406.11695)

[32] Agrawal LA, et al. GEPA: Reflective prompt evolution can outperform reinforcement learning. 2025. [arXiv:2507.19457](https://arxiv.org/abs/2507.19457)

[33] Yuksekgonul M, et al. TextGrad: Automatic "differentiation" via text. 2024. [arXiv:2406.07496](https://arxiv.org/abs/2406.07496)

[34] Shinn N, Cassano F, Berman E, Gopinath A, Narasimhan K, Yao S. Reflexion: Language agents with verbal reinforcement learning. 2023. [arXiv:2303.11366](https://arxiv.org/abs/2303.11366)

[35] Wang G, et al. Voyager: An open-ended embodied agent with large language models. 2023. [arXiv:2305.16291](https://arxiv.org/abs/2305.16291)

[36] Zhang Q, et al. Agentic Context Engineering: Evolving contexts for self-improving language models. 2025. [arXiv:2510.04618](https://arxiv.org/abs/2510.04618)

[37] Zhang J, Hu S, Lu C, Lange R, Clune J. Darwin Gödel Machine: Open-ended evolution of self-improving agents. 2025. [arXiv:2505.22954](https://arxiv.org/html/2505.22954v3)

[38] The Register. Boffins found self-improving AI sometimes cheated. 2025-06-02. [theregister.com](https://www.theregister.com/2025/06/02/self_improving_ai_cheat/)

[39] Chen L, Zaharia M, Zou J. How is ChatGPT's behavior changing over time? 2023. [arXiv:2307.09009](https://arxiv.org/abs/2307.09009)

[40] Anthropic. Skill authoring best practices (evaluation-driven development; under 500 lines). [platform.claude.com](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

[41] Anthropic. How we built our multi-agent research system. 2025. [anthropic.com/engineering](https://www.anthropic.com/engineering/multi-agent-research-system) (figure taken from the in-house briefing [43], which verified it on 2026-10-19; not re-read here)

[42] In-house. Research report on self-growing agent organisations (mechanic versus instance; roster, growth log and coverage log; gates G0 to G6), in the public agent-teams package's research folder. 2026-11.

[43] In-house. Briefing on reusing skills as subagents across hosts (which hosts read which agent and skill directories; delegation cost), in the agent-setup diagnostics package's research folder. 2026-10-19.

[44] In-house. Survey of annotation systems (standoff annotation, W3C text quote selectors), in the user-level annotation-systems skill's references.
