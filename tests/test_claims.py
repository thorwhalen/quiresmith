"""The claim ledger's data rules and change rule: only the verifier marks a claim checked."""

import json
import subprocess

import pytest

import quiresmith
from quiresmith import claims
from quiresmith.claims import check_rows
from quiresmith.util import QuiresmithError


def _row(**over):
    row = {
        "id": "c-0001",
        "text": "Tide pools refill twice a day.",
        "where": {
            "file": "chapters/01-tides.md",
            "quote": {"exact": "refill twice a day"},
        },
        "sources": [
            {
                "key": "doe2020",
                "locator": "p. 4",
                "quote": {"exact": "two high tides each day"},
            }
        ],
        "status": "supported",
        "written_by": "main",
        "checked_by": "verifier",
        "checked_at": "2026-12-09",
        "note": "",
    }
    row.update(over)
    return row


@pytest.fixture
def ledger_project(project):
    (project / "chapters" / "01-tides.md").write_text(
        "# Tides\n\nThe pools refill twice a day.\n"
    )
    (project / "sources" / "sources.json").write_text(
        json.dumps([{"id": "doe2020", "type": "book", "title": "Shores"}])
    )
    return project


def _rules(project, *rows):
    found = check_rows(
        list(enumerate(rows, 1)), ledger="claims/01-tides.jsonl", project=project
    )
    return {f["rule"] for f in found if f["level"] == "error"}


def test_a_good_row_passes(ledger_project):
    assert _rules(ledger_project, _row()) == set()
    assert (
        _rules(
            ledger_project,
            _row(status="unchecked", checked_by=None, checked_at=None, sources=[]),
        )
        == set()
    )


def test_only_the_verifier_may_mark_checked(ledger_project):
    assert "only-verifier" in _rules(ledger_project, _row(checked_by="researcher"))
    assert "only-verifier" in _rules(ledger_project, _row(checked_by=None))


def test_the_writer_cannot_check_its_own_claim(ledger_project):
    assert "self-check" in _rules(ledger_project, _row(written_by="verifier"))


def test_supported_needs_a_source_quote(ledger_project):
    assert "supported-no-quote" in _rules(
        ledger_project, _row(sources=[{"key": "doe2020"}])
    )


def test_unknown_status_and_unknown_source_key(ledger_project):
    assert "row-status" in _rules(ledger_project, _row(status="probably"))
    bad = [{"key": "nobody1999", "quote": {"exact": "x"}}]
    assert "source-unknown" in _rules(ledger_project, _row(sources=bad))


def test_quote_must_be_in_cached_source_text(ledger_project):
    cache = ledger_project / "sources" / "text"
    cache.mkdir(parents=True)
    (cache / "doe2020.txt").write_text(
        "There are two high\n tides each day on this coast."
    )
    assert _rules(ledger_project, _row()) == set()  # whitespace is normalized
    (cache / "doe2020.txt").write_text("Something else entirely.")
    assert "quote-drift" in _rules(ledger_project, _row())


def test_duplicate_ids_and_missing_checked_at(ledger_project):
    assert "row-duplicate" in _rules(ledger_project, _row(), _row())
    assert "checked-at" in _rules(ledger_project, _row(checked_at=None))


def test_check_reads_ledgers_and_counts(ledger_project):
    ledger = ledger_project / "claims" / "01-tides.jsonl"
    rows = [
        _row(),
        _row(id="c-0002", status="unchecked", checked_by=None, checked_at=None),
    ]
    ledger.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n")
    report = quiresmith.check_claims(ledger_project)
    assert report["counts"]["supported"] == 1 and report["counts"]["unchecked"] == 1
    assert {f["rule"] for f in report["findings"]} == {"row-json"}


def _git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


@pytest.mark.skipif(
    subprocess.run(["git", "--version"], capture_output=True).returncode != 0,
    reason="needs git",
)
def test_change_rule_on_commits(ledger_project):
    root = ledger_project
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "Test")
    ledger = root / "claims" / "01-tides.jsonl"
    ledger.write_text(
        json.dumps(_row(status="unchecked", checked_by=None, checked_at=None)) + "\n"
    )
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "draft")
    assert quiresmith.check_commit(root)["ok"]

    ledger.write_text(
        json.dumps(_row()) + "\n"
    )  # marked supported by a non-verifier commit
    _git(root, "commit", "-q", "-am", "writer marks it")
    report = quiresmith.check_commit(root)
    assert (
        not report["ok"] and report["findings"][0]["rule"] == "checked-outside-verifier"
    )

    _git(root, "reset", "-q", "--hard", "HEAD~1")
    ledger.write_text(json.dumps(_row()) + "\n")
    _git(root, "commit", "-q", "-am", "verify chapter 1\n\nChecked-by: verifier")
    assert quiresmith.check_commit(root)["ok"]

    (root / "chapters" / "01-tides.md").write_text("# Tides\n\nChanged.\n")
    _git(root, "commit", "-q", "-am", "sneaky\n\nChecked-by: verifier")
    report = quiresmith.check_commit(root)
    assert (
        not report["ok"] and report["findings"][0]["rule"] == "verifier-outside-claims"
    )


MANUSCRIPT = """---
title: Tides
---

# Tides

The moon pulls the sea [1]. Nothing cited here. It happens twice a day, e.g. at dawn. [2, 3]

| Port | Range [1-2] |

```
not a claim [1].
```

Code `a[1]` is not a citation. A [1](https://example.org) link is not one either [9].

## References

1. A. Author, Tides, 2020. https://example.org/tides.
2. B. Author,
   Seas.
[3] C. Author, Moons. <https://example.org/m>
"""


def test_seed_writes_unchecked_rows_and_sources(project):
    (project / "chapters" / "01-tides.md").write_text(MANUSCRIPT, encoding="utf-8")
    result = quiresmith.tools.claims_seed("01-tides", path=str(project))
    assert (result["rows_added"], result["sources_added"]) == (4, 3)
    assert [f["rule"] for f in result["findings"]] == ["reference-unlisted"]
    ledger = project / "claims" / "01-tides.jsonl"
    rows = [json.loads(x) for x in ledger.read_text(encoding="utf-8").splitlines()]
    assert [[s["key"][-1] for s in r["sources"]] for r in rows] == [
        ["1"],
        ["2", "3"],
        ["1", "2"],
        [],
    ]
    assert {r["status"] for r in rows} == {"unchecked"}
    sources = json.loads((project / "sources" / "sources.json").read_text("utf-8"))
    assert sources[0]["URL"] == "https://example.org/tides"
    assert sources[1]["title"] == "B. Author, Seas."
    checked = claims.check(str(project))
    assert checked["ok"] and not checked["findings"]


def test_seed_again_only_adds(project):
    chapter = project / "chapters" / "01-tides.md"
    chapter.write_text(MANUSCRIPT, encoding="utf-8")
    quiresmith.tools.claims_seed("01-tides", path=str(project))
    ledger = project / "claims" / "01-tides.jsonl"
    before = ledger.read_text(encoding="utf-8")
    again = quiresmith.tools.claims_seed("01-tides", path=str(project))
    assert (again["rows_added"], again["sources_added"]) == (0, 0)
    assert ledger.read_text(encoding="utf-8") == before
    chapter.write_text(
        MANUSCRIPT.replace("# Tides\n", "# Tides\n\nNew fact [1].\n"), encoding="utf-8"
    )
    grown = quiresmith.tools.claims_seed("01-tides", path=str(project))
    assert grown["rows_added"] == 1
    assert ledger.read_text(encoding="utf-8").startswith(before)
    assert json.loads(ledger.read_text("utf-8").splitlines()[-1])["id"] == "c-0005"


def test_seed_refuses_the_verifier_as_writer(project):
    (project / "chapters" / "01-tides.md").write_text(MANUSCRIPT, encoding="utf-8")
    with pytest.raises(QuiresmithError):
        quiresmith.tools.claims_seed(
            "01-tides", path=str(project), written_by="verifier"
        )
