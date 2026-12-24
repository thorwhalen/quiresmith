"""labels (dry run), map, lint of notes, check, install-skills, the verifier guard and the CLI."""

import json
import os
import shutil
import subprocess
import sys
from types import SimpleNamespace

import pytest

import quiresmith
from quiresmith import repomap
from quiresmith.__main__ import main
from quiresmith.labels import issue_forms
from quiresmith.settings import label_set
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


def _project_config(project, extra: str) -> None:
    config = project / ".quiresmith.yaml"
    config.write_text(config.read_text() + extra)


def test_project_labels_merge_by_name(project):
    _project_config(
        project,
        "labels:\n"
        "  - {name: needs-human, description: Waiting on the author.}\n"
        "  - {name: review, color: '000000', route: {to: editor}}\n",
    )
    entries = {e["name"]: e for e in label_set(project)}
    assert len(entries) == 11  # ten from the package, one added
    assert entries["needs-human"]["description"] == "Waiting on the author."
    assert entries["needs-human"]["color"] == "d93f0b"  # kept from the package
    assert quiresmith.label_commands([entries["review"]])[0][:6] == [
        "gh", "label", "create", "review", "--color", "000000",
    ]  # fmt: skip


def test_issue_forms_come_from_the_label_list(project):
    forms = issue_forms(label_set(project))
    assert {
        "idea.yml",
        "research.yml",
        "verify.yml",
        "draft.yml",
        "figure.yml",
        "config.yml",
    } == set(forms)
    on_disk = project / ".github" / "ISSUE_TEMPLATE" / "figure.yml"
    assert on_disk.read_text() == forms["figure.yml"]
    assert "labels:\n- figure\n" in forms["figure.yml"]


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


def test_routes_come_from_labels_and_text_outside_markers_kept(project):
    _project_config(project, "labels:\n  - {name: draft, route: {to: editor}}\n")
    agents = project / "AGENTS.md"
    agents.write_text(agents.read_text() + "\nOur own closing note.\n")
    quiresmith.write_map(project)
    text = agents.read_text()
    assert "| `draft` | editor |  |" in text
    assert text.endswith("Our own closing note.\n")


def test_map_check_fails_on_a_kind_that_is_not_a_label(project):
    map_path = project / "map.yaml"
    map_path.write_text(
        map_path.read_text().replace("kinds: [figure]", "kinds: [figure, sketch]")
    )
    found = quiresmith.check_map(project)["findings"]
    kind = [f for f in found if f["rule"] == "map-kind"]
    assert len(kind) == 1 and "'sketch'" in kind[0]["message"]


def test_project_checks_override_the_package(project):
    _project_config(project, "checks:\n  map: {root_file_max_lines: 3}\n")
    settings = quiresmith.load_settings(project)
    assert settings["map"]["root_file_max_lines"] == 3
    assert settings["map"]["ignore_top_level"] == ["build"]  # merged, not replaced
    rules = {f["rule"] for f in quiresmith.check_map(project)["findings"]}
    assert "root-too-long" in rules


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


def test_lint_passes_thresholds_and_maps_kit_findings(project):
    _project_config(project, "checks:\n  figures: {density_min: 9}\n")
    (project / "chapters" / "01-tides.md").write_text("# Tides\n")
    seen = {}

    def fake_lint(chapters, **kwargs):
        seen.update(kwargs, chapters=chapters)
        return {"ok": False, "findings": [
            {"code": "figure_missing", "severity": "error", "path": str(chapters[0]),
             "line": 4, "message": "file not found", "section": None},
        ]}  # fmt: skip

    report = quiresmith.lint(str(project), render=SimpleNamespace(lint=fake_lint))
    assert seen["thresholds"] == {"density_min": 9}
    kit = [f for f in report["findings"] if f["part"] == "kit"]
    assert kit == [{
        "level": "error", "rule": "figure_missing", "message": "file not found",
        "file": "chapters/01-tides.md", "line": 4, "part": "kit",
    }]  # fmt: skip
    assert not report["ok"]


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
    assert [(r["name"], r["action"], r["method"]) for r in rows] == [
        ("quiresmith-setup", "install", "copy")
    ]
    dest = tmp_path / "skills" / "quiresmith-setup"
    assert not dest.is_symlink()
    skill = (dest / "SKILL.md").read_text()
    assert "quiresmith-version:" in skill and "name: quiresmith-setup" in skill
    assert [r["action"] for r in quiresmith.install_skills(home=str(tmp_path))] == [
        "ok"
    ]


def test_install_skills_replaces_an_older_quiresmith_copy(tmp_path):
    dest = tmp_path / "skills" / "quiresmith-setup"
    dest.mkdir(parents=True)
    (dest / "SKILL.md").write_text(
        "---\nname: quiresmith-setup\nmetadata:\n  quiresmith-version: 0.0.0\n---\nOld.\n"
    )
    assert [r["action"] for r in quiresmith.install_skills(home=str(tmp_path))] == [
        "install"
    ]
    assert "Old." not in (dest / "SKILL.md").read_text()


# --------------------------------------------------------------- verifier guard


def _guard(project, target):
    payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": target}})
    script = project / ".claude" / "hooks" / "quiresmith_claims_guard.py"
    return subprocess.run(
        [sys.executable, str(script)], input=payload, capture_output=True, text=True,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(project)},
    )  # fmt: skip


def test_verifier_guard_allows_claims_only(project):
    assert _guard(project, "claims/01.jsonl").returncode == 0
    assert _guard(project, str(project / "claims" / "01.jsonl")).returncode == 0
    refused = _guard(project, "chapters/01.md")
    assert refused.returncode == 2 and "claims/" in refused.stderr
    assert _guard(project, "claims/../chapters/01.md").returncode == 2


def _git(where, *args):
    ident = ["-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    ident += ["-c", "commit.gpgsign=false"]
    subprocess.run(["git", "-C", str(where), *ident, *args], check=True, env=env)


@pytest.mark.skipif(not shutil.which("git"), reason="needs git")
@pytest.mark.parametrize("sub", ["", "book"])
def test_verifier_guard_allows_claims_in_a_worktree(tmp_path, project, sub):
    repo = tmp_path / "repo"
    shutil.copytree(project, repo / sub, dirs_exist_ok=True)
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "init")
    tree = tmp_path / "elsewhere" / "tree"
    _git(repo, "worktree", "add", "-q", "-b", "other", str(tree))
    book = repo / sub
    assert _guard(book, str(tree / sub / "claims" / "01.jsonl")).returncode == 0
    assert _guard(book, str(tree / sub / "chapters" / "01.md")).returncode == 2
    assert _guard(book, str(tree / sub / "claims/../AGENTS.md")).returncode == 2
    # a repository of its own is not a worktree of this one
    stranger = tmp_path / "stranger"
    _git(tmp_path, "init", "-q", str(stranger))
    assert _guard(book, str(stranger / sub / "claims" / "01.jsonl")).returncode == 2


@pytest.mark.skipif(
    not shutil.which("git") or os.name == "nt", reason="needs git and symlinks"
)
def test_verifier_guard_does_not_follow_a_symlinked_project_folder(tmp_path, project):
    repo, outside = tmp_path / "repo", tmp_path / "outside"
    shutil.copytree(project, repo / "book", dirs_exist_ok=True)
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "init")
    tree = tmp_path / "tree"
    _git(repo, "worktree", "add", "-q", "-b", "other", str(tree))
    (tree / "book").rename(tree / "moved")
    (outside / "claims").mkdir(parents=True)
    (tree / "book").symlink_to(outside)
    target = str(outside / "claims" / "01.jsonl")
    assert _guard(repo / "book", target).returncode == 2


@pytest.mark.skipif(not shutil.which("git"), reason="needs git")
@pytest.mark.parametrize("sub", ["", "book"])
def test_change_rule_in_a_project_inside_its_repository(tmp_path, project, sub):
    repo = tmp_path / "repo"
    book = repo / sub
    shutil.copytree(project, book, dirs_exist_ok=True)
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "init")
    ledger = book / "claims" / "01.jsonl"
    ledger.write_text('{"id": "c-1", "status": "unchecked"}\n')
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "draft")
    ledger.write_text('{"id": "c-1", "status": "supported"}\n')
    _git(repo, "commit", "-qam", "sneaky")
    sneaky = quiresmith.claims.check_commit(str(book))
    assert [f["rule"] for f in sneaky["findings"]] == ["checked-outside-verifier"]
    _git(repo, "commit", "--amend", "-qm", "checked\n\nChecked-by: verifier")
    assert quiresmith.claims.check_commit(str(book))["ok"]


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


def test_build_and_lint_delegate_to_bindmark(project):
    (project / "chapters" / "01-tides.md").write_text(
        "---\ntitle: Tides\nvisibility: public\n---\n# Tides\n\nThe pools refill twice a day.\n\n"
        "![**Pools refill twice a day.** Two peaks.](../figures/f01-tides.svg)\n\n"
        "::: {.detail}\nHow it was measured.\n:::\n"
    )
    report = quiresmith.lint(str(project))
    kit = [f for f in report["findings"] if f["part"] == "kit"]
    assert any(f["rule"] == "figure_missing" and f["level"] == "error" for f in kit), (
        kit
    )
    assert all(f["file"] == "chapters/01-tides.md" for f in kit if f.get("file"))
    (project / "figures" / "f01-tides.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10" aria-label="two peaks"><text x="1" y="5">x</text></svg>'
    )
    human = quiresmith.build(str(project), edition="human")
    assert human["ok"] and (project / "build" / "full" / "human" / "book.html").exists()
    agent = quiresmith.build(str(project), edition="agent")
    assert (project / "build" / "full" / "agent" / "llms.txt").exists(), agent
    assert "book" not in agent


def test_public_cut_refused_with_unsupported_claims(project):
    (project / "chapters" / "01-tides.md").write_text(
        "# Tides\n\nThe pools refill twice a day.\n"
    )
    row = {
        "id": "c-1", "text": "t", "where": {"file": "chapters/01-tides.md"}, "status": "unsupported",
        "written_by": "main", "checked_by": "verifier", "checked_at": "2026-12-09", "sources": [],
    }  # fmt: skip
    (project / "claims" / "01-tides.jsonl").write_text(json.dumps(row) + "\n")
    seen = {}

    def fake_build(chapters, **kwargs):
        seen.update(kwargs)
        return {"out_dir": kwargs["out_dir"]}

    fake = SimpleNamespace(build=fake_build)
    with pytest.raises(quiresmith.QuiresmithError, match="unsupported claims c-1"):
        quiresmith.build(str(project), cut="public", render=fake)
    assert seen == {}
    result = quiresmith.build(str(project), edition="human", render=fake)
    assert result["claims"]["unsupported"] == 1
    assert seen["outputs"] == ("chapters", "book", "print") and seen["cut"] == "full"
    assert seen["title"] == "A Field Guide to Tidal Pools"
    assert result["out_dir"] == str(project.resolve() / "build" / "full")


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


@pytest.mark.skipif(not shutil.which("git"), reason="needs git")
@pytest.mark.parametrize("sub", ["", "livre-é"])
def test_change_rule_reads_non_ascii_paths(tmp_path, project, sub):
    repo = tmp_path / "repo"
    book = repo / sub
    shutil.copytree(project, book, dirs_exist_ok=True)
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "init")
    ledger = book / "claims" / "01-marées.jsonl"
    ledger.write_text('{"id": "c-1", "status": "unchecked"}\n', encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "draft")
    ledger.write_text('{"id": "c-1", "status": "supported"}\n', encoding="utf-8")
    _git(repo, "commit", "-qam", "sneaky")
    sneaky = quiresmith.claims.check_commit(str(book))
    assert [f["rule"] for f in sneaky["findings"]] == ["checked-outside-verifier"]
    _git(repo, "commit", "--amend", "-qm", "checked\n\nChecked-by: verifier")
    assert quiresmith.claims.check_commit(str(book))["ok"]


@pytest.mark.skipif(not shutil.which("git"), reason="needs git")
def test_commit_check_names_outside_files_from_the_repository_and_wants_a_project(
    tmp_path, project
):
    repo = tmp_path / "repo"
    shutil.copytree(project, repo / "book", dirs_exist_ok=True)
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "init")
    (repo / "claims.md").write_text("x\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "checked\n\nChecked-by: verifier")
    report = quiresmith.claims.check_commit(str(repo / "book"))
    assert [f["file"] for f in report["findings"]] == ["claims.md"]
    with pytest.raises(quiresmith.QuiresmithError, match="no quiresmith project"):
        quiresmith.claims.check_commit(str(repo))


@pytest.mark.skipif(not shutil.which("git"), reason="needs git")
def test_guard_ignores_git_variables(tmp_path, project, monkeypatch):
    repo = tmp_path / "repo"
    shutil.copytree(project, repo, dirs_exist_ok=True)
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "init")
    tree = tmp_path / "tree"
    _git(repo, "worktree", "add", "-q", "-b", "other", str(tree))
    stranger = tmp_path / "stranger"
    _git(tmp_path, "init", "-q", str(stranger))
    monkeypatch.setenv("GIT_DIR", str(stranger / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(stranger))
    assert _guard(repo, str(tree / "claims" / "01.jsonl")).returncode == 0
