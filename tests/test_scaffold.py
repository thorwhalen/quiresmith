"""init is idempotent, adopts an existing folder without overwriting, and builds the right repo commands."""

import hashlib
from pathlib import Path

import quiresmith
from quiresmith import scaffold


def _tree(root: Path) -> dict:
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def test_init_lays_out_the_project(project):
    for rel in [
        "AGENTS.md", "CLAUDE.md", "README.md", "map.yaml", "editions.yaml", ".gitignore",
        ".quiresmith.yaml", "team/team.yaml", "sources/sources.json",
        ".claude/agents/verifier.md", ".claude/skills/quiresmith-work/SKILL.md",
        ".claude/hooks/quiresmith_claims_guard.py", ".github/ISSUE_TEMPLATE/idea.yml",
        ".claude/rules/chapters.md",
    ]:  # fmt: skip
        assert (project / rel).is_file(), rel
    assert "A Field Guide to Tidal Pools" in (project / "README.md").read_text()
    assert not (project / ".claude/skills/quiresmith-setup").exists()  # user level only
    assert quiresmith.check_map(project)["ok"]


def test_init_twice_changes_nothing(project):
    before = _tree(project)
    again = quiresmith.init(str(project))
    assert {f["action"] for f in again["files"]} == {"keep"}
    assert {t["action"] for t in again["sync"]["team"]} == {"unchanged"}
    assert _tree(project) == before


def test_init_adopts_existing_content(tmp_path):
    root = tmp_path / "manuscript"
    (root / "chapters").mkdir(parents=True)
    (root / "chapters" / "01-tides.md").write_text("# Tides\n")
    (root / "README.md").write_text("My own readme.\n")
    (root / "AGENTS.md").write_text("# House notes\n\nKeep this.\n")
    result = quiresmith.init(str(root), title="Tides")
    assert result["ok"]
    assert (root / "README.md").read_text() == "My own readme.\n"
    assert (root / "chapters" / "01-tides.md").read_text() == "# Tides\n"
    agents = (root / "AGENTS.md").read_text()
    assert agents.startswith("# House notes\n\nKeep this.\n")
    assert "<!-- quiresmith:map:begin -->" in agents and "## Who does what" in agents


def test_dry_run_touches_nothing_and_new_repo_is_not_public(tmp_path, recorder):
    root = tmp_path / "new"
    result = quiresmith.init(
        str(root), create_repo=True, owner="someone", dry_run=True, runner=recorder
    )
    assert not root.exists()
    assert recorder.calls == []
    gh = result["commands"][-1]
    assert gh[:4] == ["gh", "repo", "create", "someone/new"] and "--private" in gh


def test_create_repo_runs_git_then_gh(tmp_path, recorder):
    root = tmp_path / "new"
    quiresmith.init(str(root), create_repo=True, runner=recorder)
    assert recorder.calls[0][:2] == ["git", "init"]
    assert (
        recorder.calls[1][:3] == ["gh", "repo", "create"]
        and "--private" in recorder.calls[1]
    )


def test_slugify():
    assert scaffold.slugify("  Hello, World!  ") == "hello-world"


def test_init_puts_gitkeep_only_in_empty_folders(tmp_path):
    root = tmp_path / "manuscript"
    (root / "chapters").mkdir(parents=True)
    (root / "chapters" / "01-tides.md").write_text("# Tides\n")
    (root / "notes").mkdir()
    (root / "notes" / ".DS_Store").write_text("")
    result = quiresmith.init(str(root), title="Tides")
    assert not (root / "chapters" / ".gitkeep").exists()
    assert (root / "notes" / ".gitkeep").exists()  # OS litter is not content
    assert (root / "figures" / ".gitkeep").exists()  # a new folder
    actions = {f["file"]: f["action"] for f in result["files"]}
    assert actions["chapters/.gitkeep"] == "skip"
    assert actions["figures/.gitkeep"] == "create"
