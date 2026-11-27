"""Session-scoped persistence for saved programs.

Programs live in JSON files under ``pickles/<session_id>/<name>.json`` so that
each browser session keeps its own set. Deleting a session's folder removes all
of its saved programs.

Program *names* come from the client, so they are restricted to a safe character
set. This keeps them from being used for path traversal (``../``), for breaking
the generated Python module name, or for escaping the per-session folder.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from app.core.sessions import current_session_id, is_valid_session_id

PROGRAM_PICKLES_FOLDER = Path("pickles")

_PROGRAM_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,100}$")


class InvalidProgramName(ValueError):
    def __init__(self, name: str) -> None:
        super().__init__(
            "Program name must be 1-100 characters of letters, digits, "
            "underscore or hyphen"
        )
        self.name = name


class SessionRequired(RuntimeError):
    def __init__(self) -> None:
        super().__init__("No session is associated with the current request")


def is_valid_program_name(name: str) -> bool:
    return _PROGRAM_NAME_RE.fullmatch(name) is not None


def _require_session_id(session_id: str | None) -> str:
    if session_id is None or not is_valid_session_id(session_id):
        raise SessionRequired
    return session_id


def _session_folder(session_id: str | None) -> Path:
    return PROGRAM_PICKLES_FOLDER / _require_session_id(session_id)


def _program_file(session_id: str | None, name: str) -> Path:
    if not is_valid_program_name(name):
        raise InvalidProgramName(name)
    return _session_folder(session_id) / f"{name}.json"


def list_programs(session_id: str | None) -> list[str]:
    folder = _session_folder(session_id)

    if not folder.is_dir():
        return []

    names = [
        path.stem
        for path in folder.glob("*.json")
        if is_valid_program_name(path.stem)
    ]

    return sorted(names)


def get_program(session_id: str | None, name: str) -> dict[str, Any] | None:
    path = _program_file(session_id, name)

    if not path.is_file():
        return None

    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None


def save_program(
    session_id: str | None, name: str, data: dict[str, Any]
) -> None:
    path = _program_file(session_id, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2))


def delete_program(session_id: str | None, name: str) -> bool:
    path = _program_file(session_id, name)

    if not path.is_file():
        return False

    path.unlink()
    return True


def save_current_program(name: str, data: dict[str, Any]) -> None:
    """Persist a program for the session bound to the current request."""
    save_program(current_session_id(), name, data)
