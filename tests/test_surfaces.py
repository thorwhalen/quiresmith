"""labels (dry run), map, lint of notes, check, install-skills, the verifier guard and the CLI."""

import json
import subprocess
import sys
from types import SimpleNamespace

import pytest

import quiresmith
from quiresmith import repomap
from quiresmith.__main__ import main
from quiresmith.labels import label_set
from quiresmith.lint import lint_notes
from quiresmith.util import data_path

# --------------------------------------------------------------------- labels


def test_labels_dry_run_builds_commands_without_calling_gh(project, recorder):
    result = quiresmith.labels(
        str(project), repo="someone/tidal-pools", dry_run=True, runner=recorder
    )
    assert recorder.calls == []
    commands = result["commands"]
    assert len(commands) == 10
    assert commands[0] == (
        "gh label create idea --color fbca04 --description 'A thought to keep. Not yet work.' "
        "--force --repo someone/tidal-pools"
    )
    assert all(c.startswith("gh label create ") and "--force" in c for c in commands)


def test_labels_apply_reports_unknown(project):
    calls = []

    def runner(argv, **_):
        calls.append(argv)
        out = "idea\nwontfix\n" if argv[:3] == ["gh", "label", "list"] else ""
        return SimpleNamespace(returncode=0, stdout=out, stderr="")

    result = quiresmith.labels(str(project), runner=runner)
    assert result["ok"] and result["unknown"] == ["wontfix"]
    assert sum(c[:3] == ["gh", "label", "create"] for c in calls) == 10


def test_project_label_file_overrides_the_default(project):
    (project / ".github" / "labels.yaml").write_text(
        "labels:\n  - {name: waiting, color: '000000'}\n"
    )
    assert quiresmith.label_commands(label_set(project)) == [
        ["gh", "label", "create", "waiting", "--color", "000000", "--force"]
    ]


# ------------------------------------------------------------------------ map


def test_map_check_finds_unlisted_and_stale(project):
    (project / "drafts").mkdir()
    report = quiresmith.check_map(project)
    assert {f["rule"] for f in report["findings"]} == {"map-unlisted"}
    agents = project / "AGENTS.md"
    agents.write_text(agents.read_text().replace("`figure-maker`", "`someone`"))
    rules = {f["rule"] for f in quiresmith.check_map(project)["findings"]}
    assert "map-stale" in rules
    assert quiresmith.write_map(project)["action"] == "update"
    assert "map-stale" not in {
        f["rule"] for f in quiresmith.check_map(project)["findings"]
    }


def test_map_routes_override_and_text_outside_markers_kept(project):
    map_path = project / "map.yaml"
    map_path.write_text(map_path.read_text() + "routes:\n  draft: {to: editor}\n")
    agents = project / "AGENTS.md"
    agents.write_text(agents.read_text() + "\nOur own closing note.\n")
    quiresmith.write_map(project)
    text = agents.read_text()
    assert "| `draft` | editor |  |" in text and text.endswith(
        "Our own closing note.\n"
    )


def test_validate_map_rejects_bad_shapes():
    assert repomap.validate_map({"areas": "x"}) == ["`areas` must be a list"]
    assert "area 'a/': missing 'holds'" in repomap.validate_map(
        {"areas": [{"path": "a/"}]}
    )


# ------------------------------------------------------------------- lint (notes)


def test_lint_notes_ids_links_orphans_citations(project):
    notes = project / "notes"
    (notes / "a.md").write_text(
        "---\nid: n-a\nkind: concept\n---\nSee [b](b.md) and [gone](missing.md).\n"
    )
    (notes / "b.md").write_text(
        "---\nid: n-a\n---\nBack to [a](a.md). As shown [@doe2020].\n"
    )
    (notes / "c.md").write_text("No front matter.\n")
    found = lint_notes(project)
    rules = {(f["rule"], f.get("file")) for f in found}
    assert ("link-broken", "notes/a.md") in rules
    assert ("note-id-duplicate", "notes/b.md") in rules
    assert ("note-id", "notes/c.md") in rules
    assert ("note-orphan", "notes/c.md") in rules
    assert ("note-orphan", "notes/a.md") not in rules
    assert ("cite-unknown", "notes/b.md") in rules


def test_lint_runs_without_the_kit(project):
    def no_kit(chapters, **_):
        raise quiresmith.QuiresmithError("broken kit")

    report = quiresmith.lint(str(project), kit=no_kit)
    assert any(f["part"] == "kit" and f["rule"] == "kit" for f in report["findings"])


# ---------------------------------------------------------------------- check


def test_check_reports_fixes_for_missing_programs():
    result = quiresmith.check(which=lambda name: None, find_module=lambda name: None)
    assert not result["ok"]
    gh = next(r for r in result["checks"] if r["name"] == "gh")
    assert not gh["ok"] and "cli.github.com" in gh["fix"]
    assert {"git", "gh", "gh-auth", "bindmark"} <= set(result["missing"])


def test_check_passes_when_everything_answers(recorder):
    result = quiresmith.check(
        which=lambda n: f"/bin/{n}", runner=recorder, find_module=lambda n: object()
    )
    assert result["ok"] and recorder.calls == [["gh", "auth", "status"]]


# ------------------------------------------------------------- install-skills


def test_install_skills_copies_setup_with_version(tmp_path):
    rows = quiresmith.install_skills(home=str(tmp_path))
    assert [r["action"] for r in rows] == ["install"]
    skill = (tmp_path / "skills" / "quiresmith-setup" / "SKILL.md").read_text()
    assert "quiresmith-version:" in skill and "name: quiresmith-setup" in skill
    assert [r["action"] for r in quiresmith.install_skills(home=str(tmp_path))] == [
        "ok"
    ]


# --------------------------------------------------------------- verifier guard


def _guard(project, target):
    payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": target}})
    script = project / ".claude" / "hooks" / "quiresmith_claims_guard.py"
    return subprocess.run(
        [sys.executable, str(script)], input=payload, capture_output=True, text=True,
        env={"CLAUDE_PROJECT_DIR": str(project), "PATH": ""},
    )  # fmt: skip


def test_verifier_guard_allows_claims_only(project):
    assert _guard(project, "claims/01.jsonl").returncode == 0
    assert _guard(project, str(project / "claims" / "01.jsonl")).returncode == 0
    refused = _guard(project, "chapters/01.md")
    assert refused.returncode == 2 and "claims/" in refused.stderr
    assert _guard(project, "claims/../chapters/01.md").returncode == 2


def test_verifier_agent_names_the_guard(project):
    text = (project / ".claude" / "agents" / "verifier.md").read_text()
    assert "quiresmith_claims_guard.py" in text and "PreToolUse" in text
    assert "memory" not in text.split("---")[1] and "Bash" not in text.split("---")[1]


# ------------------------------------------------------------------------ CLI


def test_cli_map_check_and_exit_status(project, capsys):
    assert main(["map", str(project), "--check"]) == 0
    assert json.loads(capsys.readouterr().out)["ok"] is True
    (project / "stray").mkdir()
    assert main(["map", str(project), "--check"]) == 1


def test_cli_expected_error_is_one_line(tmp_path, capsys):
    code = main(["map", str(tmp_path)])
    assert code != 0
    assert "no map.yaml" in capsys.readouterr().err


def test_skill_templates_are_spec_clean():
    from quiresmith.util import split_front_matter

    folders = [*data_path("skills").iterdir(), *data_path("project_skills").iterdir()]
    assert len(folders) == 5
    for folder in sorted(folders):
        meta, _ = split_front_matter((folder / "SKILL.md").read_text())
        assert meta["name"] == folder.name
        assert set(meta) <= {
            "name",
            "description",
            "license",
            "compatibility",
            "metadata",
            "allowed-tools",
        }
        assert len(meta["description"]) <= 1024


# --------------------------------------------------------- bindmark delegation


def test_build_and_kit_lint_delegate_to_bindmark(project):
    pytest.importorskip("bindmark")
    pytest.importorskip("bindmark.render")
    (project / "chapters" / "01-tides.md").write_text(
        "---\ntitle: Tides\n---\n# Tides\n\nThe pools refill twice a day.\n\n"
        "::: {.detail}\nHow it was measured.\n:::\n"
    )
    human = quiresmith.build(str(project))
    assert human["ok"] and (project / "build" / "full" / "human").is_dir()
    agent = quiresmith.build(str(project), edition="agent")
    assert (project / "build" / "full" / "agent" / "llms.txt").exists(), agent
    report = quiresmith.lint(str(project))
    assert not [
        f for f in report["findings"] if f["part"] == "kit" and f["level"] == "error"
    ]


def test_public_cut_refused_with_unsupported_claims(project):
    (project / "chapters" / "01-tides.md").write_text(
        "# Tides\n\nThe pools refill twice a day.\n"
    )
    row = {
        "id": "c-1", "text": "t", "where": {"file": "chapters/01-tides.md"}, "status": "unsupported",
        "written_by": "main", "checked_by": "verifier", "checked_at": "2026-12-09", "sources": [],
    }  # fmt: skip
    (project / "claims" / "01-tides.jsonl").write_text(json.dumps(row) + "\n")
    with pytest.raises(quiresmith.QuiresmithError, match="unsupported claims c-1"):
        quiresmith.build(str(project), cut="public", render=lambda *a, **k: {})
    seen = {}
    result = quiresmith.build(
        str(project), render=lambda chapters, **kw: seen.update(kw) or {"done": True}
    )
    assert result["claims"]["unsupported"] == 1 and seen["edition"] == "human"
    assert seen["title"] == "A Field Guide to Tidal Pools"


def test_editions_fallback_matches_bindmark():
    pytest.importorskip("bindmark")
    from importlib import resources

    import yaml

    theirs = resources.files("bindmark").joinpath("data", "editions.yaml").read_text()
    assert yaml.safe_load(data_path("editions.yaml").read_text()) == yaml.safe_load(
        theirs
    )


def test_install_skills_leaves_a_foreign_folder_alone(tmp_path):
    dest = tmp_path / "skills" / "quiresmith-setup"
    dest.mkdir(parents=True)
    (dest / "SKILL.md").write_text(
        "---\nname: quiresmith-setup\n---\nSomeone else's.\n"
    )
    assert [r["action"] for r in quiresmith.install_skills(home=str(tmp_path))] == [
        "conflict"
    ]
    assert "Someone else's." in (dest / "SKILL.md").read_text()


def test_only_the_setup_skill_is_user_level():
    # data/skills/ is what fleet tooling links into a user's Claude home; the project
    # skills are templates rendered into each project and must not live there.
    assert sorted(p.name for p in data_path("skills").iterdir()) == ["quiresmith-setup"]
