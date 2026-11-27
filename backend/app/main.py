import tempfile
from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import Any, Literal

from chrpypy.parser.entry import _split_statements, _transform  # noqa
from chrpypy.parser.parser import parser
from chrpypy.parser.transformer import (
    RuleTransformer,
    _ConstraintDeclarationTransformer,  # noqa
)
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from seemlesspy.base import seemlessify

from app.core.database import (
    InvalidProgramName,
    is_valid_program_name,
    save_current_program,
)
from app.core.sessions import SessionMiddleware, current_session_id
from app.deps import logger, setup_logging
from app.routers.health import health_router
from app.routers.program import program_router
from app.websocket import setup_secure_websocket
from chrpypy import Program as ChrpypyProgram


class Program(ChrpypyProgram):
    def __init__(
        self,
        name: str | None = None,
        folder: str | None = None,
        *,
        use_cache: bool = True,
        compile_on: Literal["first_post", "rule", "compile"] = "first_post",
        max_history: int = 50,
        auto_reset_rules: bool = True,
        builtin_rules_activation: bool = True,
        restore_state_on_recompile: bool = True,
    ) -> None:
        # Names flow into filesystem paths and Python module names, so reject
        # anything unsafe before doing any work with them.
        if name is not None and not is_valid_program_name(name):
            raise InvalidProgramName(name)

        if folder is not None:
            logger.warning(
                "Ignoring client-provided folder %r; using session build dir",
                folder,
            )

        super().__init__(
            name,
            folder=None,
            use_cache=use_cache,
            traces=True,
            compile_on=compile_on,
            max_history=max_history,
            auto_reset_rules=auto_reset_rules,
            builtin_rules_activation=builtin_rules_activation,
            restore_state_on_recompile=restore_state_on_recompile,
        )
        self._source = ""

        if not is_valid_program_name(self.name):
            raise InvalidProgramName(self.name)

        session_id = current_session_id()
        if session_id is None:
            raise RuntimeError("Programs can only be created within a session")

        # Never let the client choose the build directory: derive it from the
        # validated session id and program name.
        self._folder = (
            Path(tempfile.gettempdir()) / "chrpypy" / session_id / self.name
        )

    def parse_source(self, source: str) -> None:
        declarations, rules = _split_statements(parser.parse(source))
        _transform(_ConstraintDeclarationTransformer(self), declarations)
        _transform(RuleTransformer(source, self, hold_compile=True), rules)
        self._source = source

    def add_rule_source(self, source: str) -> None:
        self.parse_rule(source, allow_python_calls=False)

    def compile_program(self, *, restore_previous_state: bool) -> None:
        self.compile(restore_previous_state=restore_previous_state)
        self._save()

    def _save(self) -> None:
        save_current_program(
            self.name,
            {
                "name": self.name,
                "source": self._source,
                "store": self.store_texts(include_builtins=False),
            },
        )

    def post_constraint(self, name: str, args: list[Any]) -> None:
        self.post(self.get_constraint(name)(*args))
        self._save()

    def store_texts(self, *, include_builtins: bool) -> list[str]:
        try:
            constraints = self.store(include_builtins=include_builtins)
        except ValueError:
            return []
        return [str(constraint) for constraint in constraints]

    def constraint_definitions(self) -> list[dict[str, Any]]:
        reset_names = {store.name for store in self._reset_stores}

        definitions: list[dict[str, Any]] = []

        for name, constraint_store in self._store_map.items():
            if name.startswith(self._BUILTIN_PREFIX):
                continue
            if name in reset_names:
                continue

            definitions.append(
                {
                    "name": name,
                    "types": [t.__name__ for t in constraint_store.types],
                }
            )

        return definitions

    def clear_store(self) -> None:
        self.reset_store()


PROGRAM_METHODS = [
    "chr",
    "to_chrpp",
    "failed",
    "reset_program",
    "parse_source",
    "add_rule_source",
    "compile_program",
    "post_constraint",
    "store_texts",
    "constraint_definitions",
    "clear_rules",
    "clear_constraints",
    "clear_store",
    "suppress_rules",
    "activate_rules",
    "get_activation_state",
    "get_traces",
]


def _log_errors(method: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(method)
    def wrapper(self: Any, *args: Any, **kwargs: Any) -> Any:
        try:
            return method(self, *args, **kwargs)
        except Exception:
            logger.exception(
                "Error in Program.%s",
                getattr(method, "__name__", "<unknown>"),
            )
            raise

    return wrapper


_init_name = "__init__"
setattr(Program, _init_name, _log_errors(Program.__init__))

for _method_name in PROGRAM_METHODS:
    setattr(
        Program,
        _method_name,
        _log_errors(getattr(Program, _method_name)),
    )

SeemlessProgram = seemlessify(
    Program,
    methods=PROGRAM_METHODS,
    properties=["headers"],
)

setup_logging()

app = FastAPI()
app.add_middleware(SessionMiddleware)

app.include_router(health_router)
app.include_router(program_router)

setup_secure_websocket(app)

if Path("frontend/dist").is_dir():
    logger.info("Found dist folder in ./frontend/dist")
    app.mount(
        "/", StaticFiles(directory="frontend/dist", html=True), name="spa"
    )
elif Path("../frontend/dist").is_dir():
    logger.info("Found dist folder in ../frontend/dist")
    app.mount(
        "/", StaticFiles(directory="../frontend/dist", html=True), name="spa"
    )
else:
    logger.warning("No dist folder found...")
