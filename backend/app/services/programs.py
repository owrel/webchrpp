from typing import Any

from app.core.database import delete_program, get_program, list_programs


def get_all(session_id: str) -> list[str]:
    return list_programs(session_id)


def get(session_id: str, program_name: str) -> dict[str, Any] | None:
    return get_program(session_id, program_name)


def remove(session_id: str, program_name: str) -> bool:
    return delete_program(session_id, program_name)
