"""Issue forms are tool-owned only when quiresmith wrote them: a project's own form is kept."""

import quiresmith

FORMS = (".github", "ISSUE_TEMPLATE")


def _form(root, name):
    return root.joinpath(*FORMS, name)


def _actions(result):
    return {f["file"]: f["action"] for f in result["sync"]["files"]}


def test_init_keeps_an_existing_issue_form(tmp_path):
    root = tmp_path / "manuscript"
    own = "blank_issues_enabled: false\ncontact_links:\n- name: Mail\n  url: https://example.org\n  about: Write to us.\n"
    _form(root, "config.yml").parent.mkdir(parents=True)
    _form(root, "config.yml").write_text(own)
    _form(root, "idea.yml").write_text("name: Our own idea form\n")
    result = quiresmith.init(str(root), title="Tides")
    assert result["ok"]
    assert _form(root, "config.yml").read_text() == own
    assert _form(root, "idea.yml").read_text() == "name: Our own idea form\n"
    actions = _actions(result)
    assert actions[".github/ISSUE_TEMPLATE/config.yml"] == "skipped"
    assert actions[".github/ISSUE_TEMPLATE/figure.yml"] == "update"  # a new form
    kept = {
        f["file"] for f in result["sync"]["findings"] if f["rule"] == "foreign-form"
    }
    assert kept == {
        ".github/ISSUE_TEMPLATE/config.yml",
        ".github/ISSUE_TEMPLATE/idea.yml",
    }


def test_sync_keeps_a_hand_edited_form_and_force_replaces_it(project):
    figure = _form(project, "figure.yml")
    figure.write_text(figure.read_text() + "# our note\n")
    result = quiresmith.sync(str(project))
    assert figure.read_text().endswith("# our note\n")
    assert {f["file"]: f["action"] for f in result["files"]}[
        ".github/ISSUE_TEMPLATE/figure.yml"
    ] == "skipped"
    quiresmith.sync(str(project), force=True)
    assert not figure.read_text().endswith("# our note\n")
    again = quiresmith.sync(str(project))  # replaced by force: ours again
    assert {f["file"]: f["action"] for f in again["files"]}[
        ".github/ISSUE_TEMPLATE/figure.yml"
    ] == "unchanged"


def test_sync_still_updates_the_forms_it_wrote(project):
    config = project / ".quiresmith.yaml"
    config.write_text(
        config.read_text()
        + "labels:\n"
        + "  - name: idea\n"
        + "    form: [{id: idea, label: The thought, required: true}]\n"
    )
    result = quiresmith.sync(str(project))
    assert "label: The thought" in _form(project, "idea.yml").read_text()
    assert {f["file"]: f["action"] for f in result["files"]}[
        ".github/ISSUE_TEMPLATE/idea.yml"
    ] == "update"


def test_a_form_equal_to_the_rendering_is_adopted(project):
    """Forms written before quiresmith recorded what it wrote are recognised by their text."""
    record = _form(project, ".quiresmith-forms.json")
    record.unlink()
    result = quiresmith.sync(str(project))
    assert {f["action"] for f in result["files"][1:]} == {"unchanged"}
    assert record.exists()
