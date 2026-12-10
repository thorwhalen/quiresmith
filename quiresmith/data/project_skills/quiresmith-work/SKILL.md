---
name: quiresmith-work
description: Work an issue in this publication project - read it, route it by its kind label through the routing table in AGENTS.md, set the native issue status, and delegate to the role agent (researcher, editor, verifier, figure-maker) or do it in the main session. Use on "work on issue N", "pick the next issue", "do the research for", "verify chapter N", "make the figure for", or a pasted issue URL.
metadata:
  audience: users
---

# Work an issue

The main session is the managing editor: it routes, it drafts, and it is the only one that talks with the owner.

1. Read the issue: `gh issue view N --comments`.
2. Find its kind label and look it up in the routing table in `AGENTS.md` (generated from `map.yaml` and the label list, whose entries carry each kind's route). `to` is who does it; `then` is who looks next.
3. Mark it started with the native issue status, when `ge` is installed:

   ```bash
   command -v ge >/dev/null && ge set-status OWNER/REPO N in-progress
   ```

   Without `ge`, skip this step. Never add progress labels.
4. Delegate:
   - `researcher`, `editor`, `verifier`, `figure-maker`: hand the subagent the issue number, the output file and the question. Give the verifier the claim ids and source keys only, never the writer's reasoning.
   - `main`: do it here. Drafting needs the owner.
   - `skill:<verb>`: follow the `quiresmith-<verb>` skill.
   - After `verifier`: you commit its work (it has no shell). Commit your own ledger changes before calling it; afterwards `git add claims/`, commit only that with the trailer `Checked-by: verifier`, and run `quiresmith claims check --commit HEAD`. Do not edit its rows; send findings back to it.
5. When the subagent returns, run the `then` role if there is one, then `quiresmith lint` and `quiresmith claims check`.
6. Comment on the issue with what was done and what is left. Close it only when the work is checked (`command -v ge >/dev/null && ge set-status OWNER/REPO N done`, else `gh issue close N`). If the owner must decide something, add `needs-human` with the question in the comment.
