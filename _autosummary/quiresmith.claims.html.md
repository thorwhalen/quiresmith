# quiresmith.claims

`quiresmith claims check`: the claim ledger’s data rules and its change rule (ADR 0004).

A ledger is one JSON Lines file per output file, `claims/<file-stem>.jsonl`, one row
per factual claim as used there:

```default
{"id": "c-0001", "text": "...", "where": {"file": "chapters/01-x.md",
 "quote": {"exact": "...", "prefix": "...", "suffix": "..."}},
 "sources": [{"key": "doe2020", "locator": "p. 4", "quote": {"exact": "..."}}],
 "status": "unchecked", "written_by": "main", "checked_by": null,
 "checked_at": null, "note": ""}
```

Data rules ([`check()`](#quiresmith.claims.check)): whoever drafts writes `unchecked` rows only; any other
status needs `checked_by` equal to the verifier’s name and different from
`written_by`, and a `checked_at` date; `supported` needs a stored source quote,
found in the source’s cached text when `sources/text/<key>.txt` exists; source keys
must be in `sources/sources.json`; the claim’s own quote must still be in its file.

Change rule ([`check_commit()`](#quiresmith.claims.check_commit)): a commit that moves any row to a checked status
must be the verifier’s (its message carries the verifier trailer), and a verifier
commit may touch only `claims/`.

### Module Attributes

| [`CHECKED`](#quiresmith.claims.CHECKED)   | Statuses only the verifier may set.   |
|------------------------------------------------------------|---------------------------------------|

### Functions

| [`check`](#quiresmith.claims.check)([path, settings])                           | Check every ledger under `claims/`; return a report with counts by status.   |
|----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|
| [`check_rows`](#quiresmith.claims.check_rows)(rows, \*, ledger[, project, settings]) | Findings for `(line, row)` pairs from one ledger file.                       |
| [`check_commit`](#quiresmith.claims.check_commit)([path, rev, settings, runner])       | Check one commit against the change rule.                                    |

### quiresmith.claims.CHECKED *= ('supported', 'unsupported', 'unverifiable', 'contested')*

Statuses only the verifier may set.

### quiresmith.claims.check(path='.', `*`, settings=None)

Check every ledger under `claims/`; return a report with counts by status.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.claims.check_commit(path='.', \*, rev='HEAD', settings=None, runner=<function subprocess_runner>)

Check one commit against the change rule. Needs `git`.

Errors: a commit without the verifier trailer that moves a row to a checked status
(or changes a checked row), and a commit with the trailer that touches anything
outside `claims/`.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### quiresmith.claims.check_rows(rows, `*`, ledger, project='.', settings=None)

Findings for `(line, row)` pairs from one ledger file.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)]
