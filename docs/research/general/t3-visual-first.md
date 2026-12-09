# Visual-first design of a technical nonfiction book: evidence, formats, toolchains, and a lintable figure-density rule

*2026-12-09. Scope: research theme 3 (visual-first book design for skimmers with limited attention, with agents reading the full prose). Requested for: the publishing-project package.*

## Summary and recommendation

- Treat the evidence for "pictures help" as conditional, not general. Mayer's corpus gives a pooled effect of g = 0.37 [1]; the spatial contiguity effect is larger (g = 0.63 [2]) but its mechanism is contested [3], and benefits shrink or reverse for experienced readers (expertise reversal [4]). A fleet-operations book will have readers at several expertise levels, so layering (not one fixed density) is the safe design.
- Larkin and Simon's argument is the strongest support for diagram-first design, and also the strongest limit: a diagram helps only when it is built to exploit spatial grouping and indexing [5]. The package should require each figure to state what it lets the reader see without computing, and reject decorative figures.
- Skimmers: the NN/g eye-tracking line shows F-shaped scanning of unformatted text, mitigated by headings, bold key terms and front-loaded points [6]. This is web evidence, not book evidence; apply it to the HTML output and treat the PDF as an extrapolation.
- Adopt "assertion-evidence" figure titles (a sentence that states the point above the figure). Evidence is from teaching slides, two conference studies [7], not books; label it as transferred.
- Single-source the layers from Markdown with Quarto: figure, caption, pull-quote, margin note, collapsible callout. Margin layout works for HTML and Typst; PDF via LaTeX is only partial [8][9]. Use Typst or HTML as the primary visual targets, LaTeX PDF as a fallback.
- Diagrams as code: Mermaid for simple flow and sequence figures, Graphviz or D2 for structure maps, Vega-Lite/Altair for data, hand-made SVG only for the few hero figures. All are text, so agents can edit them; licences are permissive except where noted (table below). No published head-to-head benchmark compares agent error rates across these languages [10]; run a small in-house test before fixing a default.
- One visual system: a single design-token file (palette, fonts, stroke widths, spacing) consumed by Mermaid themeVariables, Graphviz/D2 themes, matplotlib/Vega-Lite configs, and the Quarto stylesheet.
- Lint figure density per chapter with a labelled-estimate rule: at least one figure per 600 words and at most one figure-free run of 900 words, with every figure carrying an assertion caption and a body reference. These thresholds are estimates, not research results (see the last section).
- Do not build interactive explorable explanations in v1: Distill, the best-known venue for them, paused in 2021 citing volunteer burnout and the cost of mentoring each article [11].

## Evidence: why figures help, and where it stops

| Source | What it supports | Boundary / caveat | Verdict |
|---|---|---|---|
| Dual coding (Paivio; Clark and Paivio) and its use as an assumption of Mayer's theory [12][13] | Separate verbal and visual channels; words plus pictures can build richer representations | Theory-level; I did not retrieve Paivio's primary text, only citing sources | adopt as rationale |
| Mayer's multimedia principles, meta-analysis of his corpus: g = 0.37 overall, moderated by design principle, outcome type, media type, with a small decline per year [1] | Pictures plus words beat words alone on average | Effect is a pooled average across lab studies, mostly short lessons, not books; the abstract names two boundary conditions without my having read them | adopt, with the caveat |
| Coherence: Mayer's tables report a median effect of 0.86, 18 of 19 tests supporting it (secondary listing) [14] | Cut decoration and "seductive" extras | Figure comes from a secondary page; verify against Mayer's table before quoting | adopt as a rule: no decorative figures |
| Spatial contiguity: g = 0.63 over 58 comparisons [2]; Ginns earlier d = 0.85 [3] | Put caption and labels next to what they describe | Cognitive-load measures largely fail to support the extraneous-load explanation, and transfer was best at a medium distance, not minimal distance [3] | adopt as default layout; do not over-claim the mechanism |
| Expertise reversal [4] | Aids that help novices can hurt experts | I read only the abstract-level summary | adopt: provide skippable layers rather than forcing one path |
| Cognitive load theory (Sweller) | Redundant or split material costs working memory | Not retrieved in this session; cited by name only | study |
| Larkin and Simon 1987 [5] | Diagrams group information by location, cutting search and enabling perceptual inference | Only diagrams built to exploit these features; "none of these points ensure an arbitrary diagram is worth 10,000 words" | adopt as the figure acceptance test |
| NN/g F-pattern [6] | Unformatted text is scanned in an F; headings, bold, lists reduce it | 2006 study plus a 2017 study of 47 people, web pages, not print | adapt for HTML |
| Assertion-evidence [7] | Sentence headlines scored 79% vs 69% on comprehension (2006); the 2011 test (55 and 56 participants) favoured assertion-evidence on complex concepts | Conference papers, slides, lecture audience; I did not read full texts | adapt for figure captions |
| Tufte (Visual Explanations, Envisioning Information) | Layout of evidence, small multiples, data-ink discipline | Not fetched; the package should study, not cite numbers | study |

## Formats and what they teach

| Format | Lesson | Cost for this project | Verdict |
|---|---|---|---|
| Head First books | Heavy mixing of image and text, conversational voice, repetition | Not verified in this session; their learning-science claims are the publisher's | study |
| Graphic guides, sketchnotes | A hand-drawn feel lowers the reading threshold | Not agent-editable; a stylized SVG kit can imitate it | adapt (style only) |
| Explorable explanations (Victor), Distill-style articles [11] | Reader manipulation of a model | Distill paused: editors cited burnout and one article could take 20 to 80 volunteer hours [11] | avoid for v1; allow one embed later |
| The Pudding, Wait But Why, McCandless | Scroll narratives, long illustrated essays, dense infographics | Not fetched in this session; evidence of effect on comprehension not checked | study as visual references |
| Tufte-style print (wide margin, sidenotes) | Keeps the main column narrow and the supporting layer beside it | Tufte CSS is MIT-licensed (checked via the GitHub licence field) | adopt the layout idea via Quarto margins |

## Progressive disclosure in print, PDF and HTML

A reading order that serves skimmers and agents: figure, then action-title caption, then pull-quote, then body; margin notes and sidebars carry tangents and definitions. Agents read the source Markdown, which contains every layer in order, so nothing is lost to skimmers' layout.

| Mechanism | Output | Notes | Verdict |
|---|---|---|---|
| `details`/`summary` element | HTML | Native collapse; I did not fetch the specification page | adopt |
| Quarto callouts with `collapse="true"`, five types (note, warning, important, tip, caution) [8] | HTML; collapse is not available for Revealjs [8] | Same Markdown source serves collapsed in HTML, expanded in print (to be verified in a test build) | adopt |
| Quarto margin content: `.column-margin`, `column: margin`, `cap-location: margin` [9] | HTML and Typst fully; LaTeX PDF partly (right margin renders as page-right), margin captions in PDF not confirmed [9] | Choose Typst for PDF | adopt with Typst |
| Tufte CSS | HTML | MIT; sidenotes without JavaScript | study as fallback |
| Pull-quotes | all | A single Markdown div class styled per output | adopt |

## Figure-centric structure

- Every key idea gets a figure, and each figure has an action title: one sentence stating the claim (the assertion-evidence form [7]). A caption then adds source and how to read it.
- Each figure gets a stable id, a one-line "what to see" note, and a body reference, so an agent can verify that the prose and the figure agree.
- Store figure source (diagram code or data plus script) beside the figure, and render at build time, so figures are regenerated rather than edited as images.
- Alt text is part of the figure record. It also serves agents that cannot see the image.

## Diagrams-as-code toolchains

Licences were read from the GitHub licence field on 2026-12-09; for Graphviz and matplotlib the field was empty, so I give no licence here and they need a manual check.

| Tool | Licence (checked) | Agent-editability | Quality notes | Verdict |
|---|---|---|---|---|
| Mermaid | MIT | Text, native in Markdown renderers | A 132-sample and a 630-task benchmark show LLMs make syntax and structure errors in Mermaid [10]; limited layout control | adopt for simple flow, sequence, state |
| D2 | MPL-2.0 | Text, themes, layout engines | Not tested here | study; try for architecture maps |
| Graphviz (DOT) | not read | Text, long-standing, LLMs wrote valid DOT in a qualitative study [10] | Automatic layout; styling needs care | adopt for graphs and trees (check licence) |
| PlantUML | LGPL-3.0 | Text, large vocabulary | Java dependency; UML-flavoured | avoid unless UML is needed |
| Excalidraw | MIT | JSON scene; agents can edit but poorly | Hand-drawn look | adapt for hero sketches |
| Vega-Lite / Altair | BSD-3-Clause | JSON or Python; declarative | Good for data; config themes accept tokens | adopt for data figures |
| Observable Plot | ISC | JavaScript | Not tested | study |
| matplotlib with a style kit | not read | Python, agents write it fluently (my judgment, not measured) | Full control; needs a shared `.mplstyle` | adopt for custom charts |
| SVG templating | n/a | Text; full control | Costly to maintain | adapt for a few hero figures |

No source found compares agent success across these languages on equal tasks [10]. Recommendation: render in a CI step, fail the build on a render error, and return the error to the figure-making agent.

## One visual system

One tokens file (colours with checked contrast, type scale, stroke widths, corner radii, spacing) generates: a Quarto theme (CSS and Typst variables), a Mermaid theme, a Graphviz/D2 theme, a Vega-Lite config, and a matplotlib style. Figures reference tokens, not hex values. A check tool fails a figure source that contains literal colours outside the token set. Colour must never be the only carrier of meaning (accessibility; not researched here).

## A lintable rule for figure density

Proposed metric (my estimate, no study found that sets thresholds for books): per chapter, count figures with an action-title caption and a body reference, divided by words of prose; and measure the longest run of prose with no figure, callout, table or pull-quote.

| Check | Threshold (labelled estimate) | Rationale |
|---|---|---|
| Figures per 1000 words | at least 1.5 | Visual-first goal; the number is a starting guess to calibrate on the first chapters |
| Longest figure-free run | at most 900 words | Scanning evidence [6] suggests unformatted stretches get skimmed; the threshold is a guess |
| Figures without action title | 0 | Assertion-evidence [7] |
| Figures without body reference | 0 | Keeps prose and figure checkable |
| Figures with literal colours outside tokens | 0 | Single visual system |
| Share of figures that are decorative | 0 (coherence [14]) | Reviewer judgment, not mechanical |

A warning, not a failure, should be the default for the first two, and the thresholds should be tuned after the owner reads one chapter. Coherence evidence argues against meeting density by adding decoration [14].

## Standard terminology

- Dual coding: verbal and imagistic information processed in separate but linked systems.
- Cognitive load: demand on limited working memory; extraneous load comes from the design of the material.
- Coherence principle: remove material that does not serve the learning goal.
- Signaling principle: add cues that highlight organization.
- Spatial contiguity principle: place related words and pictures near each other.
- Segmenting: present material in learner-paced parts.
- Expertise reversal effect: aids that help novices lose effect or hurt experts [4].
- Split-attention effect: learners must mentally integrate separate sources.
- Assertion-evidence: a sentence headline stating the claim, supported by visual evidence [7].
- Action title: consulting term for a headline stating the conclusion (I did not source it; it matches assertion-evidence).
- Small multiples: repeated same-scale charts for comparison (Tufte).
- Diagrams as code: figures generated from text source at build time.
- Design tokens: named values (colour, spacing, type) shared across outputs.

## What we did not ask but should have

- Does the evidence for skimming apply to book readers on phones and tablets? NN/g reports an F-pattern on mobile but gives no sample size [6].
- Accessibility: alt text, contrast, and colour-blind safe palettes; the PDF needs tagged output.
- Figure licensing and provenance: figures derived from private notes must not enter a public repo.
- How agents verify a figure: render to image, then a vision check against the caption and prose.
- Cost of maintenance when the fleet changes: figures from code can go stale; link each to the claim it supports so the verify loop can flag it.
- Whether readers want the collapsed layers in print at all.

## Open questions

- Which of Typst or HTML is the primary visual target, and what does the Quarto Typst output cost in layout quality in a test build?
- Licences for Graphviz and matplotlib (the GitHub field was empty).
- In-house benchmark: which diagram language do the project's agents write correctly most often?
- Calibrate the figure-density thresholds on the first two chapters.
- I did not retrieve the primary texts of Paivio, Sweller, Mayer (2009, 2021), Tufte, or the Head First, Pudding, Wait But Why, McCandless formats; those rows rest on named knowledge or secondary summaries and are marked "study".
- Search budget: about 8 searches used; no search refusals occurred. The Wiley page for Larkin and Simon returned 403, so I relied on search summaries.

## REFERENCES

1. [A meta-analysis of Richard Mayer's multimedia learning research (NSF PAR record)](https://par.nsf.gov/biblio/10637927)
2. [Schroeder NL, Cenkci AT. Spatial contiguity and spatial split-attention effects in multimedia learning environments: a meta-analysis. Educ Psychol Rev, 2018 (catalogue record)](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........04cb527aa23bcab8284e6ebdd56359d5)
3. [Do measures of cognitive load explain the spatial split-attention principle in multimedia learning environments? A systematic review (journal record)](https://www.ovid.com/journals/jedup/pdf/10.1037/edu0000372~do-measures-of-cognitive-load-explain-the-spatial) and [Frontiers in Education record](https://doi.org/10.3389/feduc.2019.00086)
4. [Kalyuga S, Ayres P, Chandler P, Sweller J. The expertise reversal effect. Educ Psychol 38(1):23-31, 2003 (repository record)](https://ro.uow.edu.au/edupapers/136)
5. [Larkin JH, Simon HA. Why a diagram is (sometimes) worth ten thousand words. Cognitive Science 11:65-99, 1987 (full text copy)](https://mechanism.ucsd.edu/bill/teaching/F12/cs200/Readings/larkin.whyadiagramissometimesworth.1987.pdf)
6. [Nielsen Norman Group. F-shaped pattern of reading on the web](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/)
7. [Garner J, Alley M, et al. Testing the effect of sentence headlines in teaching slides (ASEE)](https://peer.asee.org/testing-the-effect-of-sentence-headlines-in-teaching-slides) and [Assertion-evidence slides appear to lead to better comprehension](https://pure.psu.edu/en/publications/assertion-evidence-slides-appear-to-lead-to-better-comprehension--2/)
8. [Quarto documentation: callouts](https://quarto.org/docs/authoring/callouts.html)
9. [Quarto documentation: article layout (margins)](https://quarto.org/docs/authoring/article-layout.html)
10. [MermaidSeqBench: an evaluation benchmark for LLM-to-Mermaid sequence diagram generation](https://arxiv.org/abs/2511.14967) and [Conceptual model interpreter for large language models](https://arxiv.org/pdf/2311.07605) and [From image to UML](https://arxiv.org/pdf/2404.11376)
11. [Distill hiatus, 2021](https://distill.pub/2021/distill-hiatus/) and [Distill editorial update, 2018](https://distill.pub/2018/editorial-update)
12. [Mayer RE. Introduction to the cognitive theory of multimedia learning (Educ Psychol Rev)](https://link.springer.com/10.1007/s10648-023-09842-1)
13. [Mayer RE, Fiorella L. Introduction to multimedia learning, Cambridge Handbook of Multimedia Learning](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/30ABD6E79E538FDA038EC264C5F870A6/9781108841580c1_3-16.pdf/introduction-to-multimedia-learning.pdf)
14. [The future of multimedia learning (edtechbooks, listing of Mayer's principle table)](https://edtechbooks.org/docx/10349)
