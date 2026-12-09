---
paths:
  - "claims/**"
---

# Claim ledgers

- One JSON object per line: `id`, `text`, `where` (`file` and a `quote` selector: `exact`, `prefix`, `suffix`), `sources` (each `key`, `locator`, `quote`), `status`, `written_by`, `checked_by`, `checked_at`, `note`.
- Whoever drafts adds rows with status `unchecked` only. Only the verifier sets any other status, and it may not check a row it wrote.
- `quiresmith claims check` enforces these rules.
