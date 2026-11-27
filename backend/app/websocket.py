"""Authenticated, origin-checked websocket endpoint for the seemless RPC.

``seemlesspy`` ships a generic ``setup_websocket`` helper, but it accepts any
connection and provides no session context. This module keeps the same wire
protocol while adding:

* an ``Origin`` check (blocks cross-site web pages from driving the RPC),
* a per-browser ``session_id`` cookie so saved programs stay isolated,
* the session id in a context variable for the duration of each call, so
  ``Program._save`` can persist into the right session namespace.
"""

from __future__ import annotations

import asyncio
import logging
import os
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from seemlesspy.connector import _resolve, manager  # noqa: PLC2701
from seemlesspy.holder import Session
from starlette.websockets import WebSocket, WebSocketDisconnect

from app.core.sessions import (
    SESSION_COOKIE_MAX_AGE,
    SESSION_COOKIE_NAME,
    is_valid_session_id,
    new_session_id,
    reset_current_session_id,
    set_current_session_id,
)

if TYPE_CHECKING:
    from fastapi import FastAPI

logger = logging.getLogger(__name__)

# Local development origins (Vite dev server and the backend itself). In
# production the app is served same-origin, so the Host/Origin comparison below
# is enough. Extra origins can be added with ALLOWED_ORIGINS=a,b.
_DEFAULT_ALLOWED_ORIGINS = frozenset(
    {
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    }
)


def _allowed_origins() -> set[str]:
    origins = set(_DEFAULT_ALLOWED_ORIGINS)

    for raw in os.getenv("ALLOWED_ORIGINS", "").split(","):
        origin = raw.strip()
        if origin:
            origins.add(origin)

    return origins


def _origin_allowed(origin: str | None, host: str | None) -> bool:
    # Non-browser clients (curl, scripts) do not send Origin. They are still
    # constrained by the loopback bind and the session cookie.
    if origin is None:
        return True

    if origin in _allowed_origins():
        return True

    # Same-origin: production serves the SPA and the websocket from one host.
    if host is not None:
        origin_netloc = urlsplit(origin).netloc
        host_netloc = urlsplit(f"//{host}").netloc

        if origin_netloc and origin_netloc == host_netloc:
            return True

    return False


def _session_cookie_header(session_id: str) -> tuple[bytes, bytes]:
    value = (
        f"{SESSION_COOKIE_NAME}={session_id}; Path=/; "
        f"Max-Age={SESSION_COOKIE_MAX_AGE}; HttpOnly; SameSite=Lax"
    )
    return (b"set-cookie", value.encode("latin-1"))


def setup_secure_websocket(app: FastAPI) -> None:
    @app.websocket("/ws")
    async def websocket_endpoint(ws: WebSocket) -> None:
        origin = ws.headers.get("origin")
        host = ws.headers.get("host")

        if not _origin_allowed(origin, host):
            logger.warning(
                "Rejected websocket connection from origin %r (host %r)",
                origin,
                host,
            )
            await ws.close(code=1008)
            return

        cookie = ws.cookies.get(SESSION_COOKIE_NAME)
        headers: list[tuple[bytes, bytes]] = []

        if is_valid_session_id(cookie):
            assert cookie is not None  # narrowed by is_valid_session_id
            session_id = cookie
        else:
            session_id = new_session_id()
            headers.append(_session_cookie_header(session_id))

        await ws.accept(subprotocol=None, headers=headers or None)

        manager.active.append(ws)
        manager.loop = asyncio.get_running_loop()
        session = Session()
        manager.sessions[ws] = session

        try:
            while True:
                data = await ws.receive_json()
                token = set_current_session_id(session_id)
                try:
                    await _resolve(data, session, ws)
                finally:
                    reset_current_session_id(token)
        except WebSocketDisconnect:
            manager.disconnect(ws)
        except Exception:
            logger.exception("WebSocket session failed")
            manager.disconnect(ws)
