# Notes, annotations and links as the source material of a research-to-publication project

*2026-12-09. Scope: how to organize notes, annotations, links, claims and sources when agents do much of the reading and writing. Requested for: the publishing-project package.*

## Summary and recommendation

- Use **plain Markdown files with YAML frontmatter, one file per note**, as the source layer. This is the shared denominator of Obsidian, Foam, Dendron, Logseq and Quartz [6][8][9], and agents read and edit it natively.
- Give every note a **stable ID in frontmatter that is independent of the filename**, and link by that ID (or by an ID-bearing filename), so renames cannot silently break links. Obsidian's rename-time link rewriting [6] only works inside Obsidian; an agent editing files on disk gets no such help. This is an engineering inference, not a sourced claim.
- Split notes by **kind in frontmatter** (`kind: source | claim | concept | structure`), using the Zettelkasten literature/permanent distinction [3][4] and Matuschak's atomic, concept-oriented, densely linked notes [1]. Keep the kind list short.
- Keep **sources in CSL-JSON** [7], keyed by stable citation keys (the Better BibTeX approach [10]), cited in prose as pandoc-style `[@key]` [11]. Do not invent a citation format.
- Track **claims explicitly**: a claim note carries a status, links to evidence (source ID plus a W3C-style quote selector [5]), and a Toulmin-style warrant/qualifier when it is contested [13]. Nanopublications [12] are the formal ancestor; do not adopt RDF, copy the shape (assertion, provenance, metadata).
- Use **transclusion by include/embed** for single-sourcing (Quarto `include` [8a], MyST `embed` [8b]) rather than copying text, since transclusion keeps one authoritative copy [14].
- Build a **linter** (a small check tool) rather than relying on convention: broken links, missing IDs, orphans, claims without evidence, citations without a bibliography entry, outputs that cite nothing. A general link checker (lychee) covers local files and anchors [15]; the project-specific rules need our own check.
- Record **traceability** (note to chapter/figure where it appears) as data in the output files, then derive the matrix; requirements traceability gives the vocabulary (forward/backward, orphan, coverage) [16].
- Avoid Luhmann-style hierarchical numbering for agent-written notes, and avoid tools whose link semantics exist only inside one app (Obsidian block IDs, which the help page says do not work outside Obsidian [6]).

## 1. Note granularity and kinds

| Practice | What it says | Verdict for agents |
|---|---|---|
| Zettelkasten (Luhmann; Ahrens) | A Zettel has an identifier, a body in own words, and references; limit to one thought; each link needs a stated context [2]. Ahrens' three kinds are fleeting, literature, permanent, but commentators say the book's terminology is muddled and that the literature/permanent boundary is disputed [3]. | Adapt. Keep one-idea-per-file and "why this link" context. Drop fleeting notes (an agent has no scratch phase worth persisting; use issues for that). |
| Luhmann numbering (1, 1a, 1a1) | Branching alphanumeric addresses give a fixed address and imply a hierarchy [2]. | Avoid. Hierarchy in the ID forces renumbering questions; a flat unique ID plus structure notes works better. |
| Structure notes / hubs | Meta-notes that organize other Zettel; may be sequential, hierarchical or overlapping [2]. | Adopt. They are the natural place for a chapter outline linking claim notes. |
| Evergreen notes (Matuschak) | Atomic, concept-oriented, densely linked; associative ontology preferred over taxonomy [1]. | Adopt for the permanent layer. Titles as full statements (Appleton adds declarative or imperative titles [4b]). |
| Maturity stages (seedling, budding, evergreen) | Names only; the cited page does not define the stages [4b]. | Adapt as a `status` field with our own definitions (see section 4). |
| Progressive summarization (Forte) | Layers: capture, bold, highlight, own-words summary, remix; earlier layers are preserved [4c]. | Study. Useful for human reading; for agents, a one-line `gist` frontmatter field per source note achieves the same skim layer cheaply. |

File granularity recommendation (estimate, unverified by experiment): one file per source, one file per claim or concept, one file per structure note. Agents load a note by path, so files of a few hundred words keep context cost low and diffs readable.

## 2. Links, anchors and transclusion

| Mechanism | Evidence | Verdict |
|---|---|---|
| Wikilinks `[[Note]]`, heading `[[Note#Heading]]`, block `[[Note#^id]]` | Obsidian supports wikilink and Markdown link syntax, heading links, block links; block ids allow only letters, digits, dashes; block references do not work outside Obsidian [6]. | Adapt. Allow wikilinks in notes (portable across Obsidian, Foam, Quartz), but resolve them by ID in our own tool; avoid block IDs as a dependency. |
| Standard Markdown links with relative paths | Obsidian can emit them (spaces encoded as `%20`) [6]. | Adopt for outputs (survives every renderer). Fragile to moves; the linter must check them. |
| Quartz resolution | Wikilinks resolved by exact path, then same folder, then shortest path; GitHub-style heading slugs [9]. | Study: shortest-path matching is ambiguous when names collide; prefer ID-unique names. |
| Dendron note references | Full-note, header, block, range references; dot-notation names [7b]. (Dendron schemas and maintenance status: not verified, the page fetched did not cover them.) | Study only. |
| Foam, Logseq | Not verified: the Foam docs page moved and its replacement returned 404; the Logseq documentation fetch exceeded size limit. | Unverified; do not rely on claims about them. |
| Transclusion (Nelson) | Coined in *Literary Machines* (1980); the same content knowably in more than one place; contrasts with copying, which creates a static duplicate [14]. | Adopt the principle: outputs embed, never paste, claim text. |
| Quarto `{{< include >}}` | Whole-file include, shortcode alone on its line, underscore-prefixed files skipped by render, metadata block in an included file applies to the includer [8a]. | Adopt for chapter assembly from section files. |
| MyST `embed` and `include` | Embed targets labelled content (`![](#label)`); include inserts whole files; circular includes warn [8b]. | Adopt if the build is MyST; the label-based embed is the closest match to "claim note appears in chapter". |
| Obsidian/Quartz `![[Note#^id]]` embeds | Documented for Quartz [9]. | Avoid in the build path; keep for human browsing. |

Anchors to evidence: the W3C Web Annotation Data Model (Recommendation, 23 February 2017) defines TextQuoteSelector (exact text plus prefix and suffix), TextPositionSelector (offsets, "very brittle"), FragmentSelector, and refinement chains [5]. For a claim citing a passage in a source, store a quote selector (`exact`, `prefix`, `suffix`) plus the source ID; a linter can then re-find the quote in the stored source text and report drift. Offsets alone are not recommended. The in-house annotation survey reaches the same standoff conclusion.

## 3. Sources and citations

| Tool/format | Evidence | Verdict |
|---|---|---|
| CSL-JSON | Items require `id` and `type`; names as `family`/`given` objects or `literal`; dates as `date-parts` or `raw` [7]. | Adopt as the single bibliography format (`references.json`). |
| Pandoc citations | `--citeproc` renders citations and a bibliography from `--bibliography` files; accepts BibTeX, BibLaTeX, CSL JSON; defaults to chicago-author-date without a `--csl` [11]. The `[@key]` syntax itself was not verified on the fetched part of the manual. | Adopt for rendering; a missing-key check belongs in our linter. |
| Better BibTeX (Zotero) | Deterministic key generation from a formula (default `auth.lower + shorttitle(3,3) + year`), clash suffix letters, existing keys change only on refresh [10]. | Adopt if Zotero is the human-side manager; otherwise generate keys once and freeze them. |
| Vancouver numbering in reports | Numbers are an output style, not an identity. | Keep keys as identity, render numbers at build. |

## 4. Claims and evidence

| Practice | Evidence | Verdict |
|---|---|---|
| Toulmin model | Claim, ground, warrant, essential; backing, qualifier, rebuttal optional [13]. | Adapt: frontmatter fields `claim`, `evidence` (list of source+selector), `qualifier`, `rebuttal`. Require `warrant` only for contested claims. |
| Nanopublication | Assertion, provenance, publication info, and a head; Trusty URI embeds a hash of the content; signed [12]. | Study; copy the separation of assertion from provenance, skip RDF and signatures. |
| Claim-evidence-reasoning, argument maps | Not searched (no budget used). | Unverified here; Toulmin covers the need. |
| Status field | Our proposal (no source): `status: unverified | sourced | contested | retired`. | Adopt; this is what the verify/correct issue label acts on. |

## 5. Traceability from note to output

Requirements traceability defines forward and backward tracing and a traceability matrix; unlinked artifacts or incomplete chains signal missing work, and the matrix grows unwieldy at thousands of artifacts [16]. Mapping: requirement is a claim note, downstream artifact is a chapter, figure or article passage, "test" is the verifier agent's check. Recommendation: each output passage carries the note ID it expresses (an include/embed [8a][8b] or a comment `<!-- from: id -->`); a script derives the matrix and reports claims never used (orphans) and passages with no claim (uncited prose).

## 6. Plain-text tool landscape

| Tool | Role | Verdict |
|---|---|---|
| Obsidian | Human editor; rewrites links on rename inside the app [6]. | Adopt as optional viewer, never as a dependency. |
| Quartz | Static site from Obsidian-style vaults [9]. | Study for a browsable private/public notes site. |
| Foam, Dendron, Logseq | Not verified (see section 2). | Defer. |
| Lychee | Checks links in Markdown/HTML/plain text, local files with `--offline`, fragments with `--include-fragments`, wikilinks with `--include-wikilinks` and a base URL; JSON/JUnit/Markdown output; exit code 2 on failed links [15]. | Adopt for broken links and anchors. |

## 7. What a linter should check

Broken or ambiguous links; duplicate IDs; notes with no ID or invalid `kind`; orphans (no inbound link and not a structure note); claims with `status: sourced` but empty `evidence`; evidence whose quote no longer matches the stored source text; citation keys absent from `references.json`; reference entries never cited; output passages with no note ID; frontmatter that fails a schema (the schema is ours to define, YAML as the container [17]). Lychee covers the first item [15]; the rest is a small Python script plus a JSON Schema, which fits "small check tools" in the package.

## Standard terminology

- Zettel / permanent note — an atomic note with ID, own-words body and references [2].
- Literature note — a note about one source, in own words [3].
- Structure note — a hub note organizing others [2].
- Evergreen note — a note written to accumulate over time [1].
- Transclusion — the same content knowably in more than one place [14].
- Standoff annotation — annotation stored apart from the annotated text (W3C model) [5].
- Selector — a way to address a text segment (quote, position, fragment) [5].
- Warrant — the statement licensing the step from ground to claim [13].
- Nanopublication — assertion plus provenance plus publication info as one citable unit [12].
- Backward/forward traceability — following an artifact to its origins or its descendants [16].

## What we did not ask but should have

- Who may edit a note: agents writing permanent notes risk laundering unverified claims; the status field and an independent verifier pass matter more than the note format.
- Source text storage: quote selectors need the source text on disk, which raises licensing and public-repo questions (a private repo by default helps; a public book repo must not carry copyrighted source text). Unresolved.
- Renaming and merging notes: need a redirect list (old ID to new ID); not researched.
- Search over notes (embedding or full text) for routing agents; out of scope here.

## Open questions

- Does the build use Quarto or MyST? The embed semantics differ [8a][8b].
- Is Zotero the human-side manager? That decides whether Better BibTeX keys are the identity [10].
- How is a quote selector re-anchored after the source is re-fetched? The W3C model defines selectors, not repair [5].
- Claim-evidence-reasoning, argument-mapping tools, Foam, Logseq and Dendron schemas were not covered by a fetch; a follow-up pass would be needed before any verdict.

## REFERENCES

[1] [Evergreen notes, Andy Matuschak](https://notes.andymatuschak.org/Evergreen_notes)
[2] [Introduction to the Zettelkasten Method, zettelkasten.de](https://zettelkasten.de/introduction/)
[3] [Concepts of Sönke Ahrens explained, zettelkasten.de, and search results on Ahrens' note types](https://zettelkasten.de/posts/concepts-sohnke-ahrens-explained/) (secondary; the book itself was not read)
[4] Ahrens S. How to Take Smart Notes. 2017 (revised 2022). Not opened; cited via [3].
[4b] [Evergreen notes, Maggie Appleton](https://maggieappleton.com/evergreens)
[4c] [Progressive Summarization, Forte Labs](https://fortelabs.com/blog/progressive-summarization-a-practical-technique-for-designing-discoverable-notes/)
[5] [Web Annotation Data Model, W3C Recommendation, 2017-02-23](https://www.w3.org/TR/annotation-model/)
[6] [Internal links, Obsidian Help](https://obsidian.md/help/links)
[7] [CSL-JSON markup, citeproc-js documentation](https://citeproc-js.readthedocs.io/en/latest/csl-json/markup.html)
[7b] [Note references, Dendron wiki](https://wiki.dendron.so/notes/f1af56bb-db27-47ae-8406-61a98de6c78c/)
[8a] [Includes, Quarto](https://quarto.org/docs/authoring/includes.html)
[8b] [Embed content, MyST](https://mystmd.org/guide/embed)
[9] [Wikilinks, Quartz](https://quartz.jzhao.xyz/features/wikilinks)
[10] [Citation keys, Better BibTeX for Zotero](https://retorque.re/zotero-better-bibtex/citing/)
[11] [Pandoc User's Guide, citations](https://pandoc.org/MANUAL.html#citations)
[12] [Nanopublications](https://nanopub.net/)
[13] [Toulmin method, Wikipedia](https://en.wikipedia.org/wiki/Toulmin_method)
[14] [Transclusion, Wikipedia](https://en.wikipedia.org/wiki/Transclusion)
[15] [lychee link checker](https://github.com/lycheeverse/lychee)
[16] [Requirements traceability, Wikipedia](https://en.wikipedia.org/wiki/Requirements_traceability)
[17] [YAML 1.2.2 specification, 2021-10-01](https://yaml.org/spec/1.2.2/)

In-house prior art consulted: the annotation-systems survey (standoff, selectors) and the existing per-essay idea-to-publish design document; no overlap with this report beyond the selector discussion.
