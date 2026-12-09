"""The command line: ``quiresmith <verb>``, generated from :data:`quiresmith.tools.COMMANDS`.

There is no hand-written parser: ``cw`` reads each function's signature. Results
print as JSON because the main callers are agents. A report whose ``ok`` is false
exits with status 1; an expected failure (:class:`~quiresmith.util.QuiresmithError`)
is one line on stderr, never a traceback.
"""

from __future__ import annotations

import functools
import inspect
import sys
from typing import Any

import cw

from .tools import COMMANDS, HIDDEN
from .util import QuiresmithError


def _plain_errors(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except QuiresmithError as e:
            raise cw.CommandError(str(e)) from e

    return wrapper


def _wrap(tree: dict) -> dict:
    return {
        k: _wrap(v) if isinstance(v, dict) else _plain_errors(v)
        for k, v in tree.items()
    }


def _config(tree: dict) -> dict:
    config: dict[str, Any] = {}
    for name, value in tree.items():
        if isinstance(value, dict):
            sub = _config(value)
            if sub:
                config[name] = sub
            continue
        entry: dict[str, Any] = {}
        for param, spec in inspect.signature(value).parameters.items():
            if param in HIDDEN:
                entry[param] = cw.HIDE
            elif str(spec.annotation).startswith("list["):
                entry[param] = {"action": "extend", "nargs": "+", "default": None}
        if entry:
            config[name] = entry
    return config


def _egress(result, **streams) -> int:
    code = cw.json_egress(result, **streams)
    failed = isinstance(result, dict) and result.get("ok") is False
    return 1 if failed else (code or 0)


def main(argv: list[str] | None = None) -> int:
    """Run the command line and return its exit status."""
    return cw.dispatch(
        _wrap(COMMANDS),
        argv,
        prog="quiresmith",
        convention=cw.MODERN,
        egress=_egress,
        config=_config(COMMANDS),
    )


if __name__ == "__main__":
    sys.exit(main())
