from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException

from app.core.sessions import get_session_id
from app.services.programs import get, get_all, remove

program_router = APIRouter(prefix="/api/program")

SessionId = Annotated[str, Depends(get_session_id)]


@program_router.get("/all")
def get_all_program(session_id: SessionId) -> list[str]:
    return get_all(session_id)


@program_router.get("/{program_name}")
def get_program(program_name: str, session_id: SessionId) -> dict[str, Any]:
    program = get(session_id, program_name)

    if program is None:
        raise HTTPException(status_code=404, detail="Program not found")

    return program


@program_router.delete("/{program_name}")
def delete_program(program_name: str, session_id: SessionId) -> None:
    if not remove(session_id, program_name):
        raise HTTPException(status_code=404, detail="Program not found")
