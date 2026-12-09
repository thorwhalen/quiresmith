---
paths:
  - "chapters/**"
---

# Chapters

- One Markdown file per chapter, with front matter: `title`, `stage` (`outline`, `draft`, `edited`, `verified`, `published`) and `visibility` (`public`, `public-after-scrub`, `private`).
- Each section: a heading that states its point, the figure, a caption whose bold first sentence is the claim, a short paragraph on what follows, the body, then `detail` blocks.
- Block roles are fenced divs: `::: {.detail}`, `::: {.agent-only}`, `::: {.human-only}`. Untagged text is in every edition.
- Cite sources as `[@key]`, with keys from `sources/sources.json`.
- Every factual claim gets a row in `claims/<file-stem>.jsonl` with status `unchecked`.
