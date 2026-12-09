---
name: quiresmith-publish
description: Build an edition of this publication project (human HTML, agent Markdown with llms.txt; full or public cut), run the checks, show the report, and release only on the owner's yes. Use on "build the book", "publish chapter N", "make the public version", "release", "cut an article from chapter N".
metadata:
  audience: users
---

# Build and publish

Publishing is the one irreversible step. Everything before the release is reversible and needs no approval; the release needs the owner's explicit yes.

1. Check: `quiresmith lint` and `quiresmith claims check`. A public cut is refused while any of its claims is `unsupported`; `unchecked` rows are counted, not blocking.
2. Build: `quiresmith build --edition human` and `quiresmith build --edition agent`, with `--cut public` for anything that leaves the project. Only this build may produce a public cut: the private-span markers are ordinary comments that any other tool would show.
3. Report to the owner in a few lines: what was built, where, the lint warnings left, the claim counts by status, and anything the public cut removed.
4. On the owner's yes: attach the build to a GitHub release (`gh release create`), or hand an article cut to the article publishing tool when one is installed. Never publish on your own.
5. Record the release on the `publish` issue and close it.
