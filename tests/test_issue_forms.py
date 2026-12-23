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
    forms = [f for f in result["files"] if f["file"].endswith(".yml")]
    assert {f["action"] for f in forms} == {"unchanged"}
    assert record.exists()


def test_a_project_synced_before_the_record_keeps_getting_its_forms(project):
    """No record yet but rendered agents: the forms on disk are quiresmith's, as before."""
    _form(project, ".quiresmith-forms.json").unlink()
    figure = _form(project, "figure.yml")
    figure.write_text("name: Figure\n# from an older label list\n")
    result = quiresmith.sync(str(project))
    assert {f["file"]: f["action"] for f in result["files"]}[
        ".github/ISSUE_TEMPLATE/figure.yml"
    ] == "update"
    assert "older label list" not in figure.read_text()
    assert not [f for f in result["findings"] if f["rule"] == "foreign-form"]


def test_a_corrupt_record_keeps_every_form_that_differs(project):
    _form(project, ".quiresmith-forms.json").write_text("not json")
    figure = _form(project, "figure.yml")
    figure.write_text(figure.read_text() + "# ours\n")
    result = quiresmith.sync(str(project))
    assert figure.read_text().endswith("# ours\n")
    assert [f["file"] for f in result["findings"] if f["rule"] == "foreign-form"] == [
        ".github/ISSUE_TEMPLATE/figure.yml"
    ]


def test_a_form_whose_label_lost_it_stays_ours(project):
    config = project / ".quiresmith.yaml"
    before = config.read_text()
    config.write_text(before + "labels:\n  - {name: idea, form: []}\n")
    quiresmith.sync(str(project))
    assert _form(project, "idea.yml").exists()  # left on disk, as before
    config.write_text(
        before
        + "labels:\n"
        + "  - name: idea\n"
        + "    form: [{id: idea, label: Back again, required: true}]\n"
    )
    result = quiresmith.sync(str(project))
    assert "label: Back again" in _form(project, "idea.yml").read_text()
    assert not [f for f in result["findings"] if f["rule"] == "foreign-form"]


def test_a_repo_with_every_form_of_its_own_keeps_them_on_the_next_sync(tmp_path):
    root = tmp_path / "manuscript"
    names = ["config.yml", "draft.yml", "figure.yml", "idea.yml", "research.yml"]
    names += ["verify.yml"]
    _form(root, "config.yml").parent.mkdir(parents=True)
    for name in names:
        _form(root, name).write_text(f"name: our own {name}\n")
    quiresmith.init(str(root), title="Tides")
    quiresmith.sync(str(root))
    for name in names:
        assert _form(root, name).read_text() == f"name: our own {name}\n"


def test_taking_forms_of_an_earlier_sync_is_reported(project):
    _form(project, ".quiresmith-forms.json").unlink()
    _form(project, "figure.yml").write_text("name: Figure\n")
    result = quiresmith.sync(str(project))
    assert [
        f["file"] for f in result["findings"] if f["rule"] == "forms-record-missing"
    ] == [".github/ISSUE_TEMPLATE/figure.yml"]


def test_a_reverted_edit_is_ours_again(project):
    figure = _form(project, "figure.yml")
    original = figure.read_text()
    figure.write_text(original + "# a note\n")
    quiresmith.sync(str(project))  # kept, reported
    figure.write_text(original)
    config = project / ".quiresmith.yaml"
    config.write_text(
        config.read_text()
        + "labels:\n"
        + "  - name: figure\n"
        + "    form: [{id: figure, label: A new figure field, required: true}]\n"
    )
    result = quiresmith.sync(str(project))
    assert "A new figure field" in figure.read_text()
    assert not [f for f in result["findings"] if f["rule"] == "foreign-form"]
