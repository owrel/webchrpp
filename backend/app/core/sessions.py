"""Per-browser session handling.

Every browser gets an opaque ``session_id`` cookie. Programs are stored and
listed per session id, so one visitor can never see another visitor's programs.
The session id is only ever used as an opaque namespace; it carries no data of
its own.
"""

from __future__ import annotations

import re
import secrets
from contextvars import ContextVar, Token
from typing import TYPE_CHECKING

from starlette.middleware.base import BaseHTTPMiddleware

# Imported at runtime (not only under TYPE_CHECKING): FastAPI resolves this
# annotation when wiring up the ``get_session_id`` dependency.
from starlette.requests import Request

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from starlette.responses import Response

SESSION_COOKIE_NAME = "session_id"
SESSION_COOKIE_MAX_AGE = 60 * 60 * 24 * 365  # one year

# token_urlsafe(32) produces 43 url-safe characters; keep a little slack.
_SESSION_ID_RE = re.compile(r"^[A-Za-z0-9_-]{16,128}$")

_current_session_id: ContextVar[str | None] = ContextVar(
    "current_session_id", default=None
)


def new_session_id() -> str:
    return secrets.token_urlsafe(32)


def is_valid_session_id(value: str | None) -> bool:
    return value is not None and _SESSION_ID_RE.fullmatch(value) is not None


def current_session_id() -> str | None:
    """Session id bound to the current request, if any."""
    return _current_session_id.get()


def set_current_session_id(session_id: str) -> Token[str | None]:
    return _current_session_id.set(session_id)


def reset_current_session_id(token: Token[str | None]) -> None:
    _current_session_id.reset(token)


class SessionMiddleware(BaseHTTPMiddleware):
    """Ensure every HTTP response carries a valid ``session_id`` cookie."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        cookie = request.cookies.get(SESSION_COOKIE_NAME)

        if is_valid_session_id(cookie):
            assert cookie is not None  # narrowed by is_valid_session_id
            session_id = cookie
            fresh = False
        else:
            session_id = new_session_id()
            fresh = True

        request.state.session_id = session_id

        response = await call_next(request)

        if fresh:
            response.set_cookie(
                SESSION_COOKIE_NAME,
                session_id,
                max_age=SESSION_COOKIE_MAX_AGE,
                httponly=True,
                samesite="lax",
                secure=request.url.scheme == "https",
                path="/",
            )

        return response


def get_session_id(request: Request) -> str:
    """FastAPI dependency returning the current session id."""
    return request.state.session_id
