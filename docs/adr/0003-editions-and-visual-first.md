# ADR 0003: Two editions from one source, and a visual-first human edition

*Status: proposed · 2026-12-09 · research: `../research/general/synthesis.md` (sections 2 and 3) and the theme reports on single-sourcing and visual-first design*

## Context

A project's corpus is read by two kinds of reader. An agent wants all the prose, in plain files, and loses nothing by length. A person reading a long nonfiction work wants to see the argument first and choose how deep to go. The same content must serve both, from one source, so that the two never drift.

A second, independent need: some passages may not leave the project. A public cut must drop them, whatever the edition.

What the research supports, and how far:

- Adding relevant pictures to words helps learning on average (g = 0.37 across 181 studies), with the effect moderated by all nine factors coded and shrinking a little each year [1]. The corpus is Mayer's experimental research; the abstract does not say any of it is book-length reading, so the transfer to a book is a judgment.
- Putting text next to the picture it explains is supported by two meta-analyses [2], though the usual cognitive-load explanation is not [3].
- Help that suits a novice can slow an expert [4]. One fixed density is wrong for a mixed readership.
- A diagram earns its place when it puts related information in one location and makes explicit what text would leave the reader to work out [5].
- People scan unformatted text; headings, front-loaded points and lists counter that. The evidence is from web pages [6].
- Headlines that state the claim beat topic labels in one study of slides [7].

None of this gives a number for how many figures a chapter needs. Every threshold below is an estimate.

## Options for marking editions

| Option | For | Against |
|---|---|---|
| A. Two source files per chapter | No tagging. | The two drift; every correction is made twice. |
| B. Conditional attributes naming the edition in the content (for example Quarto's `.content-visible when-profile="human"` [8]) | Works today in one toolchain. | Content names its outputs, so adding an output means editing content. An unknown profile name is silently ignored [8]. |
| C. A small closed vocabulary of block roles, mapped to editions in one file outside the content | Content says what a block *is*; the mapping says what each edition does with it. New outputs are a mapping change. Unknown values can be an error. This is how DITA separates content from its filter [9][10]. | One more file. The filter must be written (it is small). |
| D. Convention by heading name (a section called "Details") | Nothing to learn. | Implicit and fragile; a renamed heading changes the edition. |

## Decision

**Option C**, with two dimensions filtered separately.

### Dimension 1: edition, by block role

One Markdown file per chapter. Blocks are marked with pandoc fenced divs or a heading attribute. The vocabulary is closed:

| Role | Meaning | Agent edition | Human edition, HTML | Human edition, PDF |
|---|---|---|---|---|
| (untagged) | The body | Included | Included | Included |
| `detail` | Supporting prose: derivations, caveats, long examples, method | Included, inline | Collapsed; opens on click | Moved to notes at the end of the chapter (default), or omitted, or inline |
| `agent-only` | Material written for machine use: exhaustive tables, checklists, procedure cards | Included | Left out | Left out |
| `human-only` | Material that only helps a person: pull quotes, a skim paragraph that restates the body | Left out | Included | Included |

```markdown
## Why the estimate holds

![**The estimate holds within 5% across all four years.** Each bar is one year.](../figures/f03-estimate.svg)

The estimate was checked against four years of records and stayed within 5%.

::: {.detail title="How the check was made"}
The records were split by year, and ...
:::

## Checklist for reuse {.agent-only}
```

- Untagged content appears in both editions. An existing manuscript therefore builds unchanged, and tagging is added one block at a time.
- A role on a heading applies to its whole section.
- Layout classes are separate from roles and never filter: `callout`, `pullquote`, `margin`. Margin content is placed beside the text in HTML and falls back to an inline aside where the output cannot do margins [11].
- The mapping is one file, `editions.yaml`:

```yaml
editions:
  agent: {detail: inline,   agent-only: include, human-only: exclude, figures: describe}
  human: {detail: collapse, agent-only: exclude, human-only: include, figures: show}
outputs:
  human-pdf: {edition: human, detail: endnotes}
```

- Filter rules, taken from DITA [10]: a block with no role is included; if any rule excludes a block it is excluded. One rule is stricter than both DITA and Quarto: a role that is not in the vocabulary stops the build.

### Dimension 2: cut, by span

A cut decides what may leave the project: `full` or `public`. It is orthogonal to the edition, so a project can build four combinations.

- Private passages are wrapped in a comment pair, `<!-- private:begin reason -->` and `<!-- private:end -->`. A comment pair can enclose any run of lines, including some rows of a table or part of a list, which a fenced div cannot.
- A passage that must read differently in the public cut is written twice: the private wording in a private span, the public wording in a `<!-- public:begin -->` and `<!-- public:end -->` pair that only the public cut keeps. Without this, a public version ends up as a second, hand-edited file, which is option A again.
- Each file also carries a `visibility` field in its front matter (`public`, `public-after-scrub`, `private`).
- The public cut is a text filter that runs before anything else, and it fails closed: an unbalanced marker stops the build, a file marked `private` is not built at all, and the output is scanned for marker remnants.
- Only the package's own build may produce a public cut. Another tool reading the same source would show the private text, because the markers are ordinary comments. For the same reason the source repository stays private while any file holds a private span. The README of every scaffolded project says so.

### Progressive disclosure

For a person, each section is laid out in the order a skimming reader meets it:

1. A heading that states the point.
2. The figure.
3. Its caption, whose first sentence, in bold, is the claim.
4. One short paragraph: what follows from the claim.
5. The body.
6. `detail` blocks, closed.

A chapter opens with one screen: a figure of the whole chapter and its key points. A reader who stops after any step has the most important part of what precedes it. This offers the layers the expertise-reversal finding asks for [4] without choosing a density on the reader's behalf.

For an agent, disclosure is by file: an `llms.txt` index in the proposed format (a title, a one-paragraph summary, lists of links [12]), then one Markdown file per chapter that starts with its summary, then figure descriptions inline. An `llms-full.txt` holds everything in one file for readers that want it. Both are written by the build; neither depends on a toolchain feature [13].

### Figure conventions

Every figure is a record, not only an image:

- A stable id (`f03-estimate`) that does not change when the figure moves.
- A source that regenerates it, kept beside it: a script, or diagram code. A figure with no source cannot be restyled and is flagged.
- A caption whose first sentence, in bold, states the claim the figure supports. The same sentence is the image's alternative text.
- A description for readers who cannot see it. It is what the agent edition prints in place of the image, with a link to the file.
- A one-line answer to "what does this let the reader see without working it out?" [5]. A figure with no answer is decoration and does not count toward density.
- At least one reference from the body text.
- Colours from the project's tokens only, so the whole book can be restyled from one file.
- Vector first: an SVG kit and scripts for charts, Graphviz for graphs, plotting libraries for data. Mermaid is allowed only when rendered to SVG before the build (its command-line renderer needs Node and a headless browser, so `quiresmith check` lists it as optional); one benchmark reports "significant capability gaps across models" in generating it [14]. A figure that fails to render stops the build and returns the error to whoever wrote it.
- An optional registry, `figures/figures.yaml` (id, file, source, kind, the claims it supports, description), for projects that reuse figures across outputs.

Interactive figures are out of scope. Distill, the journal most associated with them, paused publishing in 2021 after its volunteer editors burned out [15].

### The figure lint

Measured on the **human-visible words** of a chapter: the text left after the human edition's filter, without `detail` blocks, code, table cells, captions and the reference list.

| Check | Threshold | Level | Basis |
|---|---|---|---|
| Figures per 1000 visible words, per chapter | at least 1.5 | warning | Estimate. No study gives a number. |
| Longest run of visible words with no figure, table, callout or pull quote | at most 900 | warning | Estimate, about three printed pages. |
| A section of more than 600 visible words with no figure | none | warning | Estimate. |
| First visual of a section within the first 200 visible words | yes | note | Estimate; puts the figure before the prose. |
| Figure without a claim caption, a description or a body reference | none | error | Convention above. |
| Figure file missing, or its source fails to render | none | error | Convention above. |
| A colour in a generated figure that is not one of the token values | none | error | Convention above. |

- Thresholds are values in the project's check configuration, not constants in code.
- Warnings never block a build. They are a list for the figure maker to work from.
- Density must not be met with decoration. The lint counts only figures that carry the "what it lets the reader see" line.
- A manuscript that predates these conventions starts with the checks for the description and for that line as warnings, with every figure counted. They are switched to their full level chapter by chapter.
- The numbers are to be calibrated: run the lint on real chapters, have the intended reader read one chapter in the human edition, then adjust.

## Consequences

- One file per chapter serves both editions. A correction is made once.
- An untagged manuscript is a valid project. The human edition gets shorter as blocks are marked `detail`.
- Authors, human or agent, must decide for each block whether it is body or detail. That is editorial work the lint cannot do; the editor role's base procedure includes it.
- The PDF cannot collapse anything. The default moves details to end-of-chapter notes, which keeps the visual-first reading order at the cost of a longer chapter tail.
- The public cut is only as safe as the marking. The fail-closed rules catch broken markers, not unmarked private text. A project that publishes should add a review of the public cut by someone other than the writer.
- The filter is a small piece of code the package must own and test, in exchange for not depending on one toolchain's conditional syntax.

## How to revisit

- If authors keep needing a role the vocabulary lacks (a second level of detail, an edition for a third audience), add it to the vocabulary and the mapping. The content model does not change.
- If readers of the PDF say the end-of-chapter notes are not read, switch the default to omitting details in print and pointing to the online edition.
- If the calibrated thresholds differ much between chapter kinds (a survey chapter against a narrative one), allow per-chapter values in front matter.
- If a project adopts Quarto as its backend, map the roles to Quarto's conditional classes in a Lua filter and keep the source as it is.
- If private text ever reaches a public build, replace comment markers with a stricter model: private material in separate files that the public cut never opens.

## REFERENCES

[1] Cromley JG, Chen R. A meta-analysis of Richard Mayer's multimedia learning research: searching for boundary conditions of design principles across multiple media types. Educational Research Review 2025;49:100730. [par.nsf.gov/biblio/10637927](https://par.nsf.gov/biblio/10637927)

[2] Schroeder NL, Cenkci AT. Spatial contiguity and spatial split-attention effects in multimedia learning environments: a meta-analysis. Educational Psychology Review 2018. [doi:10.1007/s10648-018-9435-9](https://doi.org/10.1007/s10648-018-9435-9) (paywalled; bibliographic record confirmed, effect size not re-read)

[3] Schroeder NL, Cenkci AT. Do measures of cognitive load explain the spatial split-attention principle in multimedia learning environments? A systematic review. Journal of Educational Psychology 2020. [doi:10.1037/edu0000372](https://doi.org/10.1037/edu0000372) (abstract read)

[4] Kalyuga S, Ayres P, Chandler P, Sweller J. The expertise reversal effect. Educational Psychologist 2003;38(1):23-31. [doi:10.1207/S15326985EP3801_4](https://doi.org/10.1207/S15326985EP3801_4) (abstract read)

[5] Larkin JH, Simon HA. Why a diagram is (sometimes) worth ten thousand words. Cognitive Science 1987;11(1):65-99. [doi:10.1111/j.1551-6708.1987.tb00863.x](https://doi.org/10.1111/j.1551-6708.1987.tb00863.x) (abstract read)

[6] Pernice K. F-shaped pattern of reading on the web: misunderstood, but still relevant (even on mobile). Nielsen Norman Group, 2017-11-12. [nngroup.com](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/)

[7] Garner JK, Alley M, Sawarynski LE, Wolfe KL, Zappe SE. Assertion-evidence slides appear to lead to better comprehension and recall of more complex concepts. ASEE Annual Conference 2011. [pure.psu.edu](https://pure.psu.edu/en/publications/assertion-evidence-slides-appear-to-lead-to-better-comprehension--2/) (abstract read)

[8] Quarto. Project profiles. [quarto.org](https://quarto.org/docs/projects/profiles.html)

[9] OASIS. DITA 1.3 part 1: conditional processing (profiling). [docs.oasis-open.org](https://docs.oasis-open.org/dita/dita/v1.3/os/part1-base/archSpec/base/condproc.html)

[10] OASIS. DITA 1.3 part 1: filtering. [docs.oasis-open.org](https://docs.oasis-open.org/dita/dita/v1.3/os/part1-base/archSpec/base/filtering.html)

[11] Quarto. Article layout (margin content). [quarto.org](https://quarto.org/docs/authoring/article-layout.html)

[12] Howard J. The /llms.txt file (proposal). 2024-09-03. [llmstxt.org](https://llmstxt.org/)

[13] Quarto. Output for LLMs (llms-txt). [quarto.org](https://quarto.org/docs/websites/website-llms.html)

[14] Shbita B, Ahmed F, DeLuca C. MermaidSeqBench: an evaluation benchmark for NL-to-Mermaid sequence diagram generation. 2025. [arXiv:2511.14967](https://arxiv.org/abs/2511.14967)

[15] Distill editorial team. Distill hiatus. 2021. [distill.pub/2021/distill-hiatus](https://distill.pub/2021/distill-hiatus/)
