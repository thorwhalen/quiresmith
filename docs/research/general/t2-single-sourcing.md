# Single-sourcing one Markdown corpus into a book, articles, infographics and agent-readable Markdown

*2026-12-09. Scope: toolchains and conventions for single-sourcing a Markdown corpus into PDF/HTML book, articles and agent-readable outputs, with an "agent edition" and a "human edition". Requested for: the publishing-project package.*

## Summary and recommendation

- Default toolchain: **Quarto** (MIT [1]) with one `_quarto.yml` book project and **profiles** for editions. Profile `agent` keeps full prose; profile `human` hides prose blocks and shows visual-first blocks, using `.content-visible when-profile=...` divs [2][3]. Sources stay plain Markdown with a small, fenced-div vocabulary.
- Render targets: HTML book, PDF via **Typst** (bundled in Quarto, no TeX install [4]), and per-page Markdown for agents via Quarto's `llms-txt: true` (`llms.txt` index plus `.llms.md` per page, with `when-format="llms-txt"` for conditional content) [5]. Quarto documents book formats HTML, PDF, Typst, Word, EPUB and AsciiDoc [6].
- Do not make Quarto the contract. The contract is the **corpus**: Markdown files with YAML frontmatter, pandoc-compatible fenced divs, and a short list of block kinds (`summary`, `detail`, `figure`, `claim`). Quarto and pandoc both read that; the toolchain is a seam (`render(corpus, edition, target)`), with pandoc plus a Lua filter as the documented fallback [7].
- Keep conditional blocks few and semantic (`.detail`, `.visual`) and map them to profiles in one table, in the DITA manner (profile = set of attribute values; the filter file lives outside the content) [8].
- The package should ship: a `_quarto.yml` template, two profile files, an `agent` edition build that also writes a concatenated `llms-full.txt` (Quarto does not document one; we would build it from the per-page files, label: our inference), a link/anchor check, and an `AGENTS.md` for the repo [9].
- For articles: render each article as standalone Markdown/HTML from the same source and hand it to the in-house Substack-draft tool; neither Substack nor Medium documents file or docx import, only URL-based import [10][11].
- Requirement: a Quarto-based path needs Quarto installed (it bundles Pandoc and Typst); a WeasyPrint path needs the Pango system library. Neither is needed for the default HTML path.

## 1. Toolchain comparison

Licences and capabilities below are from the pages cited; where a column is blank, it was not verified in this session (stated, not guessed).

| Tool | Licence | PDF path / install weight | Conditional text | Cross-refs, citations | Agent-friendliness | Verdict |
|---|---|---|---|---|---|---|
| Quarto books [6] | MIT [1] | LaTeX (TinyTeX about 100 MB, auto-installs packages [12]) or Typst (bundled in Quarto [4]) | `.content-visible` / `.content-hidden` with `when-format`, `when-meta`, `when-profile` [2][3]; profiles also merge a per-profile config [3] | Chapter cross-refs; Typst bibliography via Typst or citeproc [4] | Markdown plus `:::` divs and YAML; own `llms.txt` output [5]; conditional attributes only affect display, not code execution [2] | **adopt** |
| Quarto manuscripts [13] | MIT | HTML site plus PDF/Word via journal templates | as Quarto | as Quarto | article-shaped, one document | **adapt** for articles only |
| Pandoc + Lua filters + defaults files [7] | not verified here (pandoc 3.5 installed locally) | LaTeX, Typst (listed output format locally), HTML to PDF via WeasyPrint | Lua filter reads `FORMAT`; custom filter needed for editions [7] | citeproc built in | plain Markdown plus custom filter | **adopt as fallback seam** |
| mdBook [14] | MPL-2.0 [14] | PDF not documented on the repo page | not documented on the repo page | not verified | plain Markdown, simple | **study** (no edition mechanism seen) |
| Jupyter Book 2 / MyST [15][16] | not stated on the docs page | PDF export documented [15] | not verified | MyST cross-refs; JSON page and `myst.xref.json` for machines [16] | MyST syntax is an extension of Markdown | **study** (strong machine-readable site, custom directive syntax) |
| Typst alone [17] | Apache-2.0 [17] | single binary (`brew install typst`) [17] | scripting, not Markdown | own | not Markdown; needs conversion | **adapt** as PDF backend only |
| Asciidoctor [18] | not verified here | PDF and EPUB3 tools exist; licence not verified | `ifdef`, `ifndef`, `ifeval` preprocessor directives, attribute-driven [18] | built in | AsciiDoc syntax, not Markdown | **avoid** (corpus must stay Markdown) |
| Sphinx, Bookdown | not verified in this session | not verified | not verified | not verified | not verified | **study** only if a reason appears |

PDF engines in more detail. Quarto's Typst route needs no TeX; LaTeX needs TinyTeX (about 100 MB) [12]. WeasyPrint implements a subset of Paged Media and suits ordinary layouts; Paged.js fills in Chromium's gaps; one secondary comparison puts Typst, WeasyPrint and Paged.js stars at about 54.6k, 9.3k and 1.4k (blog, treat with caution) [19]. No source found directly compares the three on book quality, so that claim is open. Quarto already lists Typst as a book format [6], which is why it is the default; WeasyPrint stays available through pandoc for HTML-first, infographic-heavy pages (our judgment, untested).

## 2. Editions: agent (full prose) and human (visual first)

Mechanism that exists today: Quarto profile `human` or `agent`, selected by `--profile` or `QUARTO_PROFILE`, with the profile's config merged over `_quarto.yml`; several profiles can be combined, first-listed wins on conflicts; a misspelled profile is silently ignored (a check tool should catch that) [3]. Blocks use `::: {.content-visible when-profile="agent"}` and `unless-profile`; the same works on spans [3].

DITA transfer. DITA's conditional processing (profiling) tags content with attributes (`audience`, `platform`, `product`, `otherprops`, `props`) and a DITAVAL file says per build what to include, exclude or flag; unmentioned values default to include, and any single attribute evaluating to exclude removes the element [8]. What transfers: (1) separate the filter from the content; (2) a default of include; (3) a small closed vocabulary of tag values. What does not: specialization and group syntax; Markdown has one class and a few attributes. Recommendation: one `edition` dimension, values `agent`, `human`, plus block classes `.visual`, `.detail`, `.skim`, each defined in a single table in the repo.

Progressive reveal in the human edition (prose revealed progressively) is a rendering concern, not a source one: in HTML, `.detail` blocks can become collapsible; in PDF they are omitted or moved to an appendix. This is our design, not sourced.

## 3. Agent-readable outputs

| Output | What it is | Source | Verdict |
|---|---|---|---|
| `llms.txt` | Markdown file at site root: required H1, blockquote summary, H2 sections of `[name](url)` links; Markdown versions of pages at the same URL with `.md` appended; discovery by `rel="alternate"` and `rel="describedby"` [20] | proposal by Jeremy Howard, 2024-09-03 [20] | **adopt** (Quarto generates it [5]) |
| per-page Markdown | Quarto writes `.llms.md` beside each page, strips navigation, rewrites internal links to `.llms.md` [5] | Quarto | **adopt** |
| `llms-full.txt` | one file with all content; not in the llms.txt page as fetched [20], not documented by Quarto [5]; other generators produce it (search result summaries) | build it ourselves | **adapt** (we build it from per-chapter files) |
| `AGENTS.md` | "a README for agents": plain Markdown, no required fields, nearest file wins in a monorepo; stewarded by the Agentic AI Foundation under the Linux Foundation [9] | agents.md | **adopt** for the repo, not for the book |
| per-chapter Markdown with frontmatter | the source itself, plus a generated map | our design | **adopt**; ship a `book-map.json` (chapter, title, summary, claims, source ids) |

Quarto's `llms-txt` doc covers websites; whether it applies to book projects was not confirmed on that page. One third-party book project says quarto 1.11 or later does it for books and older versions write a minimal chapter list [21] (single secondary source). Verify before relying on it.

## 4. Figures and infographics

Not researched in depth. Quarto supports figures, tables and callouts in Markdown, and Typst notes that default image sizes may differ from other formats, so widths should be set explicitly [4]. Recommendation: infographics are generated files (SVG first) referenced by Markdown with alt text and a caption; the alt text doubles as the agent edition's description of the visual.

## 5. Articles from the same source

Substack's help centre lists import from other platforms and was not fetchable here (HTTP 403); a search summary says import is by URL or CSV and found no docx or Markdown upload [10]. Medium's import is a single story URL, applies a canonical link to the original, and you must have the right to import [11]. So the practical route is: publish article HTML (or Markdown) at a URL we control, or use the in-house tool that turns Markdown into an unpublished Substack draft and syndicates with canonical URLs (it keeps footnotes, captions, LaTeX and images, refuses tables unless a mode is chosen) [22]. The in-house per-essay loop already treats that package as its publishing seam [23]. Single-sourcing means: article = a chapter or a `.qmd` with `format: gfm` or Substack-safe Markdown; no tables, images in their own paragraphs, per the tool's refusal list [22].

## Standard terminology

- Single-sourcing — one authored source rendered to many outputs.
- Docs-as-code — documentation kept as text in version control, built by CI.
- Conditional processing / profiling (DITA) — filtering or flagging content by attribute values at build time [8].
- DITAVAL — the file that states which attribute values to include, exclude or flag [8].
- Profile (Quarto) — a named config overlay plus `when-profile` content filter [3].
- Fenced div — pandoc/Quarto `:::` block carrying classes and attributes [2].
- Lua filter — pandoc plugin editing the AST between parse and write [7].
- llms.txt / llms-full.txt — Markdown index for LLMs / one-file expansion [20].
- AGENTS.md — repository instructions for coding agents [9].
- Paged Media — CSS specification family for print layout (print-css.rocks tools review) [19].

## What we did not ask but should have

- Who guarantees that the two editions stay in agreement? A verifier agent should diff claims between editions (the agent edition is the source of truth; visual blocks must cite a claim id).
- Does the book need EPUB? Quarto lists it [6]; not tested.
- Accessibility of the human edition (alt text, PDF/UA): Quarto's Typst output can validate PDF/A and PDF/UA with veraPDF (needs Java) [4].
- Reproducibility: pin Quarto and Typst versions in the repo (Quarto bundles its own Typst; check `quarto typst --version` [4]).
- Citations and provenance per claim: see the annotation-systems survey (standoff annotations) for anchoring notes to source spans; not repeated here.
- Licensing of the output: public repo vs private default affects what the `agent` edition may expose.

## Open questions

- Does `llms-txt: true` work for `project: type: book` in the Quarto version we pin? (Not confirmed on its page [5]; one secondary source says yes from 1.11 [21].)
- Can profiles alter chapter lists per edition cleanly (merged `_quarto-<name>.yml` implies yes [3]; untested)?
- Typst versus LaTeX output quality for image-heavy layouts; no direct comparison found [19].
- Substack's current import options (official page returned 403) [10].
- Licences for Asciidoctor, Sphinx, Bookdown, Pandoc not verified in this session.

## REFERENCES

1. [quarto-dev/quarto-cli README (MIT licence)](https://github.com/quarto-dev/quarto-cli)
2. [Quarto: conditional content](https://quarto.org/docs/authoring/conditional.html)
3. [Quarto: project profiles](https://quarto.org/docs/projects/profiles.html)
4. [Quarto: Typst output](https://quarto.org/docs/output-formats/typst.html)
5. [Quarto: output for LLMs (llms-txt)](https://quarto.org/docs/websites/website-llms.html)
6. [Quarto: books](https://quarto.org/docs/books/)
7. [Pandoc: Lua filters](https://pandoc.org/lua-filters.html)
8. [OASIS DITA 1.3: conditional processing (profiling)](https://docs.oasis-open.org/dita/dita/v1.3/os/part1-base/archSpec/base/condproc.html)
9. [AGENTS.md](https://agents.md/)
10. [Substack help: importing posts](https://support.substack.com/hc/en-us/articles/360037830351-How-do-I-import-my-posts-from-another-platform-such-as-Mailchimp-WordPress-Medium-or-Ghost-) (403 on fetch; content known only from a search summary)
11. [Medium help: importing a post](https://help.medium.com/hc/en-us/articles/214550207-Import-post)
12. [Quarto: PDF engines and TinyTeX](https://quarto.org/docs/output-formats/pdf-engine.html)
13. [Quarto: manuscripts](https://quarto.org/docs/manuscripts/)
14. [rust-lang/mdBook](https://github.com/rust-lang/mdBook)
15. [Jupyter Book 2 documentation](https://jupyterbook.org/stable/)
16. [MyST: machine-readable site metadata](https://mystmd.org/guide/website-metadata)
17. [typst/typst](https://github.com/typst/typst)
18. [Asciidoctor: conditionals](https://docs.asciidoctor.org/asciidoc/latest/directives/conditionals/)
19. [print-css.rocks tools](https://print-css.rocks/tools); [self-hosted PDF generation comparison, 2026-06-25](https://www.pistack.xyz/posts/2026-06-25-self-hosted-pdf-document-generation-weasyprint-wkhtmltopdf-typst-pagedjs/)
20. [llms.txt proposal](https://llmstxt.org/)
21. [Bioconductor BiocBook: serving the book to AI assistants](https://bioconductor.org/books/release/BiocBookDemo/pages/Chapter-5.html) (secondary)
22. In-house: README of the Markdown-to-Substack-draft and syndication package.
23. In-house: design note of the per-essay idea-to-publish package (publishing as a seam).
