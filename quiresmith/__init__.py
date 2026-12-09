"""quiresmith: agent primitives that set up and run research-to-publication projects in a GitHub repository.

A person says "I want to write X"; quiresmith lays out a repository for it (chapters,
notes, sources, claim ledgers, figures), gives it labels and a map agents can trust,
and renders a team of role agents (researcher, editor, verifier, figure maker) and
skills into the project's own ``.claude/`` folder. The book kit ``bindmark`` builds
the editions.

>>> import quiresmith
>>> sorted(quiresmith.base_roles())
['editor', 'figure-maker', 'researcher', 'verifier']

The functions below are the whole public surface; each takes a project path and
returns plain data. The command line exposes the same verbs (``quiresmith --help``).
"""

from .build import build
from .check import check
from .claims import check as check_claims
from .claims import check_commit
from .install import install_skills
from .labels import label_commands, labels
from .lint import lint
from .repomap import check_map, write_map
from .scaffold import init, sync
from .settings import label_set, load_settings
from .team import add as team_add
from .team import base_roles, file_status, render_role
from .team import check as team_check
from .team import render as team_render
from .team import retire as team_retire
from .team import upgrade as team_upgrade
from .util import QuiresmithError

__all__ = [
    "QuiresmithError",
    "base_roles",
    "build",
    "check",
    "check_claims",
    "check_commit",
    "check_map",
    "file_status",
    "init",
    "install_skills",
    "label_commands",
    "label_set",
    "labels",
    "load_settings",
    "lint",
    "render_role",
    "sync",
    "team_add",
    "team_check",
    "team_render",
    "team_retire",
    "team_upgrade",
    "write_map",
]
