---
name: quiresmith-capture
description: Capture an idea for this publication project as a GitHub issue labelled idea and, when it is worth keeping as knowledge, as a note in notes/. Use when the owner says "note this", "idea:", "add this to the book", "remember this for chapter N", "capture", or drops a link, quote or thought to keep.
metadata:
  audience: users
---

# Capture an idea

1. One idea per capture. If the message holds several, capture each.
2. Open an issue labelled `idea` (the form `.github/ISSUE_TEMPLATE/idea.yml` gives its fields): the idea in the owner's words, why it matters, and the output file it may belong to. `gh issue create --label idea --title "..." --body "..."`.
3. If it is knowledge rather than a task (a concept, a source, a structural insight), also write `notes/<id>.md` with front matter `id`, `kind` (`source`, `concept`, `structure`), `title`, and a link to the issue. Ids are stable and never reused.
4. A link or a quote becomes a source entry in `sources/sources.json` (CSL-JSON, at least `id`, `type`, `title`, `URL`) only after it has been opened.
5. Owner notes are dated. A standing instruction about how a role should work is also proposed as an overlay item through the `quiresmith-team` skill, with the note as its origin.
6. Reply with the issue link, and the note path if one was written.
