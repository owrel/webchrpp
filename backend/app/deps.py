import logging
import os

logger = logging.getLogger(__name__)


class Formatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        record.relativepath = os.path.relpath(record.pathname)
        message = super().format(record)
        return f"{message}"


def setup_logging() -> None:
    handler = logging.StreamHandler()

    formatter = Formatter(
        fmt="%(asctime)s | %(filename)s:%(lineno)d : %(message)s",
        datefmt="%H:%M:%S",
    )
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    for h in root_logger.handlers[:]:
        root_logger.removeHandler(h)

    root_logger.addHandler(handler)
