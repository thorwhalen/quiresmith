# Next: what v1 leaves out, and gaps in neighbouring tools

v1 is the smallest set a first project uses end to end (ADR 0002, "Build order"). Each item below ships when its trigger first occurs.

## Deferred in quiresmith

| Piece | Trigger | Notes |
|---|---|---|
| Anchor re-anchoring in `team upgrade` | The first release that changes a base procedure's wording | `team upgrade` holds a role whose anchor broke on its old file and version. Re-anchoring would find a moved quote under the same heading and record a `reanchor` ledger line (ADR 0001). |
| Fork automation (`mode: fork` plus `team/forks/<role>.base.md`) | A project needs a fork | `render` already leaves a forked role alone; the base snapshot is written by hand for now. |
| Promotion of `mechanic` items upstream | A project has one | Forward as an upstream issue with nothing from the project in it; retire on absorption. |
| Distil-from-memory step of the `team` skill | Roles start writing memory | Roles ship without `memory` (it adds write tools); adding it is a widening change that needs `approved_by`. |
| Settings-level variant of the verifier guard (matched on `agent_type`) | The first headless (`-p`) verifier run | Front-matter hooks of a project agent wait for the workspace trust dialog, which `-p` does not accept. The guard script is already in `.claude/hooks/`; the variant is one entry in `.claude/settings.json`. |
| Probe A with a model, and Probe B | Before relying on the rendered agents in a paid session | ADR 0001, "The smallest test". The deterministic half of Probe A is in the test suite. |
| URL liveness in `claims check` | The first verify pass over real sources | Use `lychee` when installed, otherwise the standard library. |
| External linters (`lychee` for links, `vale` for house style) in `lint` | A project adopts a style guide or has many outside links | A `checks.yaml` entry each, run when installed; not in v1. |
| `publisher=` seam (where a finished build goes) | A second destination besides a GitHub release | v1 releases through the `publish` skill (`gh release create`, or `penult`/`article`). |
| `/doctor prompt-audit` in `team check` | When the host command is scriptable | Reports contradictions between project rules and role procedures. |
| Overlay comments preserved on `team add` | When a project starts annotating overlays by hand | `add` and `retire` re-dump the YAML file, which drops comments. |
| PDF, EPUB, DOCX | A project asks for print | Behind `render=`; bindmark's optional PDF first. |
| An MCP or HTTP surface | An outside agent needs the verbs | `quiresmith.tools.COMMANDS` is the list to wrap. |
| A Claude Code plugin | A public audience wants the skills without `pip`, or the host documents run-time agent binding | Behind the install seam (ADR 0002). |

## Gaps in neighbouring tools (to file there)

- **penult: a Markdown seed.** The `publish` skill should hand penult a Markdown file cut from the corpus as the seed of one article; until then it opens an issue holding the cut. Filed: [thorwhalen/penult#7](https://github.com/thorwhalen/penult/issues/7).
- **opsward: a publication-project template.** opsward's generator and score do not know this layout (`map.yaml`, rendered agents, overlays, claim ledgers), so its score of a quiresmith project is misleading. Filed: [addaix/opsward#114](https://github.com/addaix/opsward/issues/114).
- **coact: the team renderer.** The pinned-base plus overlay renderer in `quiresmith/team.py` is a candidate to move into coact, next to `coact.emit_agent`. Filed: [addaix/coact#61](https://github.com/addaix/coact/issues/61).
