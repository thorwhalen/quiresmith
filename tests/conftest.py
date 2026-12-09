"""Shared fixtures: a fresh project folder, and a recording runner that never runs anything."""

from pathlib import Path
from types import SimpleNamespace

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


class Recorder:
    """A runner that records each command and answers with a canned result."""

    def __init__(self, returncode=0, stdout="", stderr=""):
        self.calls = []
        self.answer = SimpleNamespace(
            returncode=returncode, stdout=stdout, stderr=stderr
        )

    def __call__(self, argv, **kwargs):
        self.calls.append(list(argv))
        return self.answer


@pytest.fixture
def recorder():
    return Recorder()


@pytest.fixture
def project(tmp_path):
    """A scaffolded project (no git, no GitHub)."""
    import quiresmith

    root = tmp_path / "tidal-pools"
    result = quiresmith.init(str(root), title="A Field Guide to Tidal Pools")
    assert result["ok"], result
    return root


@pytest.fixture
def roles_dir():
    return FIXTURES / "roles"
