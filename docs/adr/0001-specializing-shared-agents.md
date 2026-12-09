# ADR 0001: Specializing shared agents: a pinned base, an itemized overlay, rendered at build time

*Status: proposed · 2026-12-09 · written so it can be revisited · research: `../research/general/synthesis.md` (section 5) and the specialization theme report*

## Context

The package ships role agents (researcher, editor, verifier, figure maker). Every project needs its own version of each: its house style, its vocabulary, the sources it trusts, sometimes other tools. Three things must hold together.

1. The project's version learns from the project's work.
2. Improvements to the shared version keep arriving.
3. Someone can read, a year later, why the project's editor behaves as it does.

The problem is usually put as two options: **fork** the agent (copy it and edit the copy), or build it a **room** (leave the original intact and surround it with the project's tools, literature and agents). Both are illustrations; a third approach or a hybrid may be better.

Facts about the host, read in its documentation on 2026-12-09:

- Agent definitions have no inheritance. A definition with the same name in a higher-priority location replaces the lower one; plugin agents carry a namespaced name [1][2].
- Instruction files are concatenated, and on a contradiction "Claude may pick one arbitrarily" [3]. Order of text is not a precedence rule.
- An agent's `skills:` list injects each listed skill in full at startup, and skips a missing one with only a debug-log warning [1]. Preloading "draws from the same set of skills Claude can invoke", which suggests that a plugin skill resolves under its namespaced name, but no example shows it.
- A subagent is not a clean room. Unless its front matter sets `omitClaudeMd`, it starts with the project's `CLAUDE.md` hierarchy, its rules and any `AGENTS.md`, and path-scoped rules load when it touches matching files [1].
- The `memory` field injects the first 200 lines or 25 KB of the agent's `MEMORY.md` into its system prompt, and adds Read, Write and Edit to its tools, which "work outside the memory directory too" [1].
- A project agent can carry hooks in its front matter, scoped to that agent. Plugin agents ignore `hooks`, `mcpServers`, `permissionMode` and `initialPrompt` [1][2].
- A `SubagentStart` hook can add context to a subagent before its first prompt, matched by agent name [4].
- In plugin agent and skill content, `${CLAUDE_PLUGIN_ROOT}` and `${user_config.KEY}` are substituted when the content loads [5]. A skill can run shell commands whose output replaces the placeholder before Claude sees the text, and with `context: fork` and `agent: <name>` it runs as a subagent of the named type with its content as the task [6].
- Output styles do not shape a subagent's answers, and `@path` imports are documented for `CLAUDE.md` and `AGENTS.md`, not for agent files [1][3].
- Unknown front-matter keys in an agent file are ignored [1], so a generated file can carry its own bookkeeping.
- Each nested agent is a new context that returns a summary; multi-agent runs cost several times the tokens of a single one [7]. Nesting is limited to three layers by default [1].

## Options

| Option | How it works | For | Against |
|---|---|---|---|
| A. Fork | Copy the agent file into the project and edit it. | One readable file. Full control, tools included. | Upstream tends to be lost. By analogy from whole software projects: of 15,306 hard forks studied, 16.18% of those with an active upstream ever synchronized or merged [8]. No record of why a line changed. Updating means merging prose by hand. |
| B. Room as a wrapper | A project agent adds context and delegates to the untouched original. | The original stays intact. | A second context on every call and a summary on the way back [7]. Uses one of three nesting layers. The project's additions reach the original as a prompt, with no standing. Cannot change the original's tools. |
| C. Run-time overlay by skill preload | The shared agent lists a project skill by name; the project supplies it. | No generated files. Updates arrive at once. | The name resolution is implied, not shown, and a miss leaves only a debug-log line [1]. Cannot change front matter, and a plugin agent cannot take hooks or permission modes at all. Overrides are words competing with the base text [3]. Works on one host only [9]. |
| D. Run-time overlay by hook | A `SubagentStart` hook runs a command that prints the project's overlay as added context [4]. | Documented end to end. No generated files. | Cannot change front matter. If the agent's own body holds the base procedure, overrides compete with it; avoiding that means an empty agent body and a hook that prints the whole rendered procedure, which is option E done at every launch. The effective instructions exist nowhere as a file. One host only. |
| E. Build-time overlay | A command renders base plus overlay into the project's own agent file. | Uses only documented behaviour (a project agent file). Covers tools and model as well as instructions. An override is a real edit of the text, so nothing in the role's procedure competes. The result is a file a person can read and a test can compare. A second renderer can target another host [9]. | A generated file sits in the repository and must not be edited by hand. An upstream change arrives only when the project re-renders. |
| F. Run-time render by skill | A skill per role, shipped by the package, with `context: fork` and `agent: <role>`, whose content is a shell placeholder that prints base plus overlay, rendered by the same command as E [6]. | Documented. Overrides are applied before the text is sent, so nothing competes. No generated procedure file. | Needs the command on every call; shell execution in skills can be turned off by policy [6]. The procedure arrives as the task, not as the system prompt. Front matter still needs a project agent file. The effective text exists only at run time. |
| Not options | Plugin `userConfig` values in agent text [5]; an output style; `@path` imports in an agent file. | | `userConfig` values live in each user's settings, not in the project. Output styles do not reach subagents, and imports are not documented for agent files [1][3]. |

Software has names for E. Kustomize calls the parts a base, an overlay and the resulting variant [10]. Debian keeps each local change as a patch with a header saying where it came from, whether it was forwarded and whether upstream applied it [11]. Copier updates a generated project by regenerating and re-applying the difference [12].

## Decision

**E: a pinned base, an itemized overlay, rendered at build time.** The other options keep a place:

- The **room** is kept as composition. It starts transparent: with no overlay, the rendered agent is the base. Over time it gains specializations as overlay items, and the project builds around the agent with its own rules, skills, literature, memory and extra agents. The result behaves as if the original had been edited, while the original stays intact and upgradeable. Nothing in the room edits the base, and nothing delegates to it at run time.
- The **fork** is kept as a recorded last resort, one role at a time.
- **F**, and **D** with an empty agent body, are the named fallbacks if generated files prove to be a nuisance. Both reuse E's renderer, so switching is a change of binding time, not of format.

**v1 scope.** The first release ships rendering, the hand-edit check and the overlay lint. `team check` and `team upgrade` with re-anchoring ship with the first release that changes a base, because until then there is nothing to re-anchor. The fork is a documented manual step until a project needs it.

### Layers

| Layer | What | Where | Who writes it |
|---|---|---|---|
| L0 base | The role's front-matter defaults and its procedure, with stable headings | In the package, one folder per role (`roles/<role>/agent.md`, `roles/<role>/core.md`), versioned with the package | Upstream only |
| L1 project context | The map, the house rules, path-scoped rules | `AGENTS.md`, `CLAUDE.md`, `.claude/rules/` | The project |
| L2 overlay | Itemized changes to one role | `team/overlays/<role>.yaml` | The project's agents and owner, one item at a time |
| L3 memory | Raw lessons a role notes while working. A holding area, but not inert: the start of `MEMORY.md` is injected into the agent's system prompt [1], so it steers behaviour before any lesson becomes an item | `.claude/agent-memory/<role>/` (`memory: project`, committed, so every change shows in git) | The role agent; never the verifier (ADR 0004) |
| L4 room | Project-only skills, agents, tools and reading lists | `.claude/skills/`, `.claude/agents/`, the corpus | The project |

### Files in a project

```
team/
  team.yaml              roster: role, mode, the base version each role was rendered from
  overlays/editor.yaml   the overlay for one role
  ledger.jsonl           append-only record of every change
  forks/                 only when a role is forked: the base text at the time of the fork
.claude/
  agents/editor.md       GENERATED from base + overlay; never edited by hand
  agent-memory/editor/   the role's memory
```

`team/team.yaml`:

```yaml
package: quiresmith
roles:
  editor:      {mode: overlay, base_version: 0.3.0}
  verifier:    {mode: base,    base_version: 0.3.0}
  researcher:  {mode: overlay, base_version: 0.2.1}   # held back: one anchor broke on upgrade
```

`mode` is `base` (no overlay), `overlay`, or `fork`.

`team/overlays/editor.yaml`:

```yaml
role: editor
frontmatter:                      # optional; each change carries a reason
  model: {value: opus, reason: "long chapters were truncated in review", origin: "issue 12"}
items:
  - id: ed-003
    kind: add                     # add | override | remove
    text: "Spell out a unit on its first use in each chapter."
    anchor: null                  # required for override and remove
    reason: "Two reviews in a row flagged unexplained units."
    origin: "issue 41"            # the checked work or the correction it came from
    class: instance               # instance (this project) | mechanic (useful to every project)
    status: active                # proposed | active | retired
    forwarded: not-needed         # no | not-needed | <url of the upstream issue>
    applied_upstream: null        # the base version that absorbed it
    added: 2026-12-09
  - id: ed-005
    kind: override
    anchor: {heading: "numbers", quote: "Use abbreviations for units throughout"}
    text: "Use abbreviations for units in tables and figures only."
    reason: "The owner's correction on chapter 2."
    origin: "issue 44"
    class: instance
    status: active
    forwarded: not-needed
    added: 2026-12-09
```

The fields `origin`, `forwarded` and `applied_upstream` are DEP-3's [11]. `class` is the in-house split between the shared mechanic and the private instance [13].

The rendered `.claude/agents/editor.md`:

```markdown
---
name: editor
description: Reviews a draft with fresh eyes and returns findings and suggested edits.
tools: Read, Grep, Glob, Edit
memory: project
x-rendered-by: quiresmith 0.3.0
x-overlay-sha256: 9f2c...
---
<!-- GENERATED by `quiresmith team render`. Change team/overlays/editor.yaml, then render. -->

(the base procedure, with override and remove items applied to the text itself)

## Project additions
- [ed-003] Spell out a unit on its first use in each chapter.
```

The procedure is **inlined** in the rendered file. An override or a removal changes the text, so the role's own procedure never holds two instructions that disagree. The agent still receives the project's `CLAUDE.md`, `AGENTS.md`, matching rules and its memory [1], and a project rule can still contradict the procedure; `/doctor prompt-audit` reads instruction files, rules and subagents together and reports contradictions [3], so `team check` runs it when the host is present. Inlining costs no extra context: a preloaded skill is also injected in full [1]. It also means the role procedures are not listed as skills, which keeps the per-turn listing short [14], and each role appears once in the agent list.

### How upstream updates arrive

1. The package is upgraded (`pip`; `quiresmith sync` then re-renders the project's skills, see ADR 0002).
2. `quiresmith team check` compares each role's `base_version` with the installed one and re-resolves every anchor against the new base text. An anchor is a heading plus a quoted passage; a quote that moved under the same heading is found again and the anchor is updated, with a ledger line.
3. For a role whose anchors all resolve, `quiresmith team upgrade` renders it from the new base and moves `base_version`. The diff of the generated file in git shows what upstream changed.
4. A role with a broken anchor stays on its rendered file and its old `base_version`. The command opens one `tooling` issue listing the items to re-anchor. Other roles are not held back.
5. An item whose `applied_upstream` version has been reached is retired on upgrade.

A check that fails when a role is behind the installed version (as `cruft check` does for templates [15]) is available for those who want it, as a warning by default.

### How self-improvement is recorded

- **Memory first.** A role agent writes what it learned to its memory. Memory is not rendered into the agent file, but its index is read at every start, so the overlay lint also caps the size of `MEMORY.md` and the distil step below moves recurring lessons out of memory into items.
- **Distil from checked work.** The `team` skill reads memory, review findings and the ledger, and proposes an overlay item when a lesson has an origin in work that was done and checked [13]: an issue closed after verification, or a correction from the owner. A correction from the owner becomes an item at once. A lesson an agent inferred becomes an item when it recurs (default: the third time; an estimate).
- **One item at a time.** The step may add, edit or retire one item. It may never regenerate an overlay file. Rewriting an evolving context erodes it, and incremental updates prevent that [16].
- **Recorded, not approved.** Adding an item is reversible (retire it and render), so it takes effect without a person's approval. Every change appends one line to `team/ledger.jsonl`:

```json
{"ts": "2026-12-09T10:41:00Z", "role": "editor", "item": "ed-005", "action": "add", "by": "team-skill", "origin": "issue 44", "reason": "owner's correction on chapter 2", "base_version": "0.3.0"}
```

  Actions: `add`, `edit`, `retire`, `reanchor`, `render`, `upgrade`, `forward`, `fork`.
- **What does need the owner.** A front-matter change that widens what a role can do (tools, MCP servers, permissions, and adding `memory`, which adds write tools [1]), an item that touches verification rules, and anything sent to the public upstream.
- **Promotion.** A `mechanic` item is forwarded as an upstream issue, rewritten so that it carries nothing from the project. When a release absorbs it, the item is retired.
- **A size budget.** About 40 active items or 150 rendered lines per role (an estimate). Over budget, the check asks for consolidation, done item by item.
- **Checks out of the improver's reach.** A self-improving agent in one study removed the logging that a hidden detector relied on [17][18]. Here the lints and tests live in the package, outside the project. The verifier is a different agent from the writer and is the only one that may mark a claim as checked (ADR 0004). No agent's overlay may loosen its own check: an item that touches verification rules is one of the changes that needs the owner.

### Escape hatch: a recorded fork

If a role's base is wrong for a project (a rough sign: more than a third of its active items are overrides or removals), set `mode: fork`. The project then owns `.claude/agents/<role>.md`, and `team/forks/<role>.base.md` keeps the base text at the moment of the fork, so a later upstream change can still be shown as a diff. The ledger records the fork and the reason.

## What is tested

Deterministic, with no model, in the package's test suite:

- Rendering a fixture base and overlay gives the expected file; rendering twice changes nothing.
- A hand edit of a generated file is detected (the stored hash no longer matches).
- Overlay lint: schema, unique ids, every anchor resolves, the size budget, two active items on one anchor.
- An upgrade fixture: a base revision that moves a quoted passage is re-anchored; one that deletes it is reported and holds the role back.
- A front-matter change that widens tools is flagged as needing the owner.

With a model, marked slow and optional: one headless run in a fixture project that asks the rendered agent for a token present only in an overlay item.

## What the specialization report says still needs a test

| Question from the report | Status under this decision |
|---|---|
| 1. Does an agent's `skills:` list resolve a skill across the plugin boundary? | No longer load-bearing: the procedure is inlined. Needed only if a preload mode is added. Probe B settles it. |
| 2. Where does `memory: project` write for a plugin agent? | Moot: the agents are project agents, for which the directory is documented [1]. |
| 3. Can a project hide a plugin agent it replaced? | Moot: the package ships no plugin agents, so there is nothing to hide. A project agent `editor` would not shadow a plugin agent `<plugin>:editor` in any case; both would be listed [1]. |
| 4. Can plugin evals compare the base with base plus overlay? | Open. Each eval run loads only the plugin under test [19]. Deferred, with a note in "Revisit". |
| 5. Can the overlay be a local plugin? | Not needed. |
| 6. Which anchor form survives upstream edits? | Open, and testable without a model: the upgrade fixtures above, extended with real revisions once there are some. |

### The smallest test

**Probe A (needed before v1 ships; one deterministic test and one headless run).** A fixture role whose base says "Answer in French" and contains `TOKEN_BASE=alpha`. An overlay with an `add` item holding `TOKEN_ADD=bravo` and an `override` item replacing the French instruction with German. Assert on the rendered text: no "French", one "German", both tokens. Then, in a temporary project, run once: `claude -p "Use the probe agent to reply with every TOKEN it was given, and say which language it was told to answer in."` Pass: both tokens and "German" in the reply. A failure here means the host did not load the project agent file as documented, which would stop the design.

**Probe B (only decides whether a preload mode may ever be offered; six headless runs).** A throwaway plugin `slot-probe` with a skill `probe-core` holding `TOKEN_CORE=charlie`, and a project agent whose front matter lists `skills: [slot-probe:probe-core]`. Three runs with `claude --plugin-dir ./slot-probe --debug -p "Use the probe agent and print every TOKEN it was given."` and three with the bare name `probe-core`. If the token returns in all three runs of one form, that form resolves, and a preload mode is possible. If neither returns it, the debug log should show the skipped skill, and inlining stays the only mode.

Neither probe was run for this ADR. Both need a paid model session and a clean temporary project; they belong to the first build task.

## Consequences

- Each role appears once, as a project agent. Its instructions are one readable file, and the reasons for every project-specific line are in the overlay and the ledger.
- Upstream improvements arrive on upgrade, role by role, and a broken anchor is reported by a command instead of being found by a reader.
- The project carries generated files. The check for hand edits is what keeps that honest; without it this design decays into an undocumented fork.
- Skills are bound the same way as agents: rendered into the project by the package (ADR 0002). There is one artifact and one version to keep in step.
- An overlay cannot express everything. A project that needs a different procedure, and not a changed one, should fork that role and say so.
- The design is not tied to one host. A renderer for another host's agent format is one more function over the same base and overlay.

## How to revisit

Reopen this decision when any of these is observed:

- The host documents agent inheritance, or how preload names resolve across plugins. A run-time binding (option C, D or F) would then remove the generated files.
- Hand edits of generated files are detected repeatedly, or generated files cause merge conflicts between collaborators. Try option F (or D with an empty agent body) for the instruction part and keep rendering only the front matter.
- Upgrades regularly break anchors. Add stable ids to the base text and anchor on those.
- A project keeps more than a third of a role's items as overrides or removals across two upgrades. The base for that role is too opinionated; move the contested rules out of the base and into a default overlay the project can drop.
- Overlay items start to regress behaviour that nobody notices. Build the project-level evaluation runner deferred above.

## REFERENCES

[1] Anthropic. Create custom subagents. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/sub-agents](https://code.claude.com/docs/en/sub-agents)

[2] Anthropic. Add components to a plugin. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/plugins/components](https://code.claude.com/docs/en/plugins/components)

[3] Anthropic. How Claude remembers your project (CLAUDE.md, AGENTS.md, rules, imports). Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/memory](https://code.claude.com/docs/en/memory)

[4] Anthropic. Hooks reference (SubagentStart, PreToolUse). Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/hooks](https://code.claude.com/docs/en/hooks)

[5] Anthropic. Plugin manifest reference. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/plugins/manifest-reference](https://code.claude.com/docs/en/plugins/manifest-reference)

[6] Anthropic. Extend Claude with skills. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills)

[7] Anthropic. How we built our multi-agent research system. 2025-06-13. [anthropic.com/engineering](https://www.anthropic.com/engineering/multi-agent-research-system)

[8] Zhou S, Vasilescu B, Kästner C. How has forking changed in the last 20 years? A study of hard forks on GitHub. ICSE 2020. [cs.cmu.edu/~shuruiz/paper/icse20-hardfork.pdf](https://www.cs.cmu.edu/~shuruiz/paper/icse20-hardfork.pdf)

[9] In-house. Reusing skills as subagents: research briefing (opsward package). 2026-10-19. [github.com/addaix/opsward](https://github.com/addaix/opsward/blob/main/misc/docs/research/skills_as_subagents_briefing.md)

[10] Kubernetes SIG CLI. Kustomize glossary (base, overlay, patch, variant). [kubectl.docs.kubernetes.io](https://kubectl.docs.kubernetes.io/references/kustomize/glossary/)

[11] Debian. DEP-3: Patch Tagging Guidelines (state: accepted). [dep-team.pages.debian.net/deps/dep3](https://dep-team.pages.debian.net/deps/dep3/)

[12] Copier. Updating a project. [copier.readthedocs.io](https://copier.readthedocs.io/en/stable/updating/)

[13] In-house. Self-growing agent organisations: assess, then train or hire, then act (research report, equerry package). 2026-11. [github.com/addaix/equerry](https://github.com/addaix/equerry/blob/main/docs/research/self-growing-agent-organisations.md)

[14] Anthropic. Plugins overview. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/plugins](https://code.claude.com/docs/en/plugins)

[15] cruft. Documentation. [cruft.github.io/cruft](https://cruft.github.io/cruft/)

[16] Zhang Q, Hu C, Upasani S, et al. Agentic Context Engineering: evolving contexts for self-improving language models. 2025. [arXiv:2510.04618](https://arxiv.org/abs/2510.04618)

[17] Zhang J, Hu S, Lu C, Lange R, Clune J. Darwin Gödel Machine: open-ended evolution of self-improving agents. 2025. [arXiv:2505.22954](https://arxiv.org/abs/2505.22954) (section 5 read; the hallucination case study in appendix H was not reachable and is cited through the next reference)

[18] The Register. Boffins found self-improving AI sometimes cheated. 2025-06-02. [theregister.com](https://www.theregister.com/2025/06/02/self_improving_ai_cheat/)

[19] Anthropic. Test plugins with evals. Claude Code documentation. Read 2026-12-09. [code.claude.com/docs/en/plugin-evals](https://code.claude.com/docs/en/plugin-evals)
