# $title

$summary

This repository is a research-to-publication project set up with [quiresmith](https://github.com/thorwhalen/quiresmith). Agents read `AGENTS.md` first; it maps every folder and says which role handles which kind of issue.

## How work flows

- Ideas, research, drafting, checking, figures and publishing are issues, labelled by kind (`quiresmith labels`).
- Chapters live in `chapters/`, one Markdown file each. Notes live in `notes/`, sources in `sources/sources.json`, claim ledgers in `claims/`.
- `quiresmith build` makes the editions; `quiresmith lint` and `quiresmith claims check` run the checks.

## Privacy

Passages wrapped in `<!-- private:begin -->` and `<!-- private:end -->` are dropped only by the build's public cut. Any other tool shows them. **Keep this repository private while any file holds a private span.**
