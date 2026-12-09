"""Gaps found on a first project: chapter order, the theme, lint false positives, per-chapter stats."""

import json
from types import SimpleNamespace

import pytest

import quiresmith
from quiresmith.__main__ import main
from quiresmith.lint import chapter_files, lint_notes


def _config(project, extra: str) -> None:
    config = project / ".quiresmith.yaml"
    config.write_text(config.read_text() + extra)


def _chapter(project, name, text="", meta=""):
    head = f"---\n{meta}---\n" if meta else ""
    (project / "chapters" / name).write_text(head + (text or f"# {name}\n"))


def _names(paths):
    return [p.name for p in paths]


# --------------------------------------------------------------- chapter order


def test_chapters_in_natural_order(project):
    for n in (1, 2, 10, 11):
        _chapter(project, f"ch{n}.md")
    assert _names(chapter_files(project)) == ["ch1.md", "ch2.md", "ch10.md", "ch11.md"]


def test_front_matter_order(project):
    _chapter(project, "ch1.md")
    _chapter(project, "ch2.md", meta="order: 1\n")
    assert _names(chapter_files(project)) == ["ch2.md", "ch1.md"]


def test_explicit_list_wins_and_lint_reports_gaps(project):
    for n in (1, 2, 3):
        _chapter(project, f"ch{n}.md")
    _config(project, "chapters: [ch3.md, ch1.md]\n")
    assert _names(chapter_files(project)) == ["ch3.md", "ch1.md", "ch2.md"]
    report = quiresmith.lint(str(project))
    unlisted = [f for f in report["findings"] if f["rule"] == "chapter-unlisted"]
    assert [f["file"] for f in unlisted] == ["chapters/ch2.md"]
    assert unlisted[0]["level"] == "warning" and unlisted[0]["part"] == "chapters"
    assert [c["file"] for c in report["chapters"]] == [
        "chapters/ch3.md",
        "chapters/ch1.md",
        "chapters/ch2.md",
    ]


def test_explicit_list_with_a_missing_file(project):
    _chapter(project, "ch1.md")
    _config(project, "chapters: [ch1.md, gone.md]\n")
    report = quiresmith.lint(str(project))
    assert any(f["rule"] == "chapters-list-missing" for f in report["findings"])
    assert not report["ok"]
    with pytest.raises(quiresmith.QuiresmithError, match="gone.md"):
        quiresmith.build(str(project))


def test_build_passes_the_ordered_chapters(project):
    for n in (10, 2):
        _chapter(project, f"ch{n}.md")
    seen = {}

    def fake_build(chapters, **kwargs):
        seen.update(kwargs, chapters=chapters)
        return {"out_dir": kwargs["out_dir"]}

    quiresmith.build(str(project), render=SimpleNamespace(build=fake_build))
    assert _names(seen["chapters"]) == ["ch2.md", "ch10.md"]
    assert "theme" not in seen  # no theme: the kit's own


# ---------------------------------------------------------------------- theme


def test_theme_goes_to_build_and_lint(project):
    _chapter(project, "ch1.md", "# One\n\nText.\n", meta="visibility: public\n")
    (project / "theme.yaml").write_text(
        'light: {c1: "#7a3cff"}\ncss: "h1 { letter-spacing: 0.02em; }"\n'
    )
    _config(project, "theme: theme.yaml\n")
    seen = {}

    def fake(chapters, **kwargs):
        seen.update(kwargs)
        return {"out_dir": kwargs.get("out_dir"), "findings": [], "chapters": []}

    kit = SimpleNamespace(build=fake, lint=fake)
    quiresmith.build(str(project), render=kit)
    assert seen["theme"] == project.resolve() / "theme.yaml"
    seen.clear()
    quiresmith.lint(str(project), render=kit)
    assert seen["theme"] == project.resolve() / "theme.yaml"
    quiresmith.build(str(project), edition="human")  # the real kit
    page = (project / "build" / "full" / "human" / "ch1.html").read_text()
    assert "--c1: #7a3cff" in page and "letter-spacing: 0.02em" in page
    assert "details.detail" in page  # the theme's css extends the default


def test_missing_theme_is_reported(project):
    _chapter(project, "ch1.md")
    _config(project, "theme: nope.yaml\n")
    report = quiresmith.lint(str(project))
    assert any(f["rule"] == "theme-missing" for f in report["findings"])
    with pytest.raises(quiresmith.QuiresmithError, match="nope.yaml"):
        quiresmith.build(str(project))


# --------------------------------------------------------- lint false positives


def test_code_and_metrics_are_not_citations_or_links(project):
    (project / "notes" / "a.md").write_text(
        "---\nid: n-a\n---\n"
        "We report NDCG@10 [and MRR@5] here, mail [x@y.org].\n"
        "Inline `[@notakey]` and `f[0](1)` are code.\n"
        "```python\nscores[k](1)\nrefs = '[@alsonot]'\n```\n"
        "A real one [@doe2020] and [see -@roe2021, p. 3].\n"
    )
    rules = {(f["rule"], f["message"]) for f in lint_notes(project)}
    cites = sorted(m for r, m in rules if r == "cite-unknown")
    assert cites == [
        "citation @doe2020 is not in sources/sources.json",
        "citation @roe2021 is not in sources/sources.json",
    ]
    assert not [m for r, m in rules if r == "link-broken"]


# ------------------------------------------------------- per-chapter statistics


def test_lint_reports_per_chapter_stats(project, capsys):
    _chapter(
        project,
        "ch1.md",
        "# One\n\nThe pools refill twice a day, and the tide sets the pace.\n",
        meta="visibility: public\n",
    )
    report = quiresmith.lint(str(project))
    (entry,) = report["chapters"]
    assert entry["file"] == "chapters/ch1.md"
    assert entry["stats"]["visible_words"] > 5 and entry["stats"]["figures"] == 0
    main(["lint", str(project)])
    printed = json.loads(capsys.readouterr().out)
    assert (
        printed["chapters"][0]["stats"]["visible_words"]
        == entry["stats"]["visible_words"]
    )
