"""
Professional logging configuration for the Pushshift processing pipeline.

Features:
    - Console logging
    - Rotating log files
    - Thread-safe
    - UTF-8 support
    - Reusable across all modules

Author:
    Oscar Caiza

Python:
    >=3.11
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from config import CONFIG


_LOGGER_NAME = "pushshift_pipeline"

_LOG_FORMAT = (
    "%(asctime)s | "
    "%(levelname)-8s | "
    "%(threadName)s | "
    "%(name)s | "
    "%(message)s"
)

_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def _build_console_handler() -> logging.Handler:
    """
    Create the console logging handler.
    """

    handler = logging.StreamHandler()

    handler.setLevel(logging.INFO)

    handler.setFormatter(
        logging.Formatter(
            fmt=_LOG_FORMAT,
            datefmt=_DATE_FORMAT,
        )
    )

    return handler


def _build_file_handler(log_directory: Path) -> logging.Handler:
    """
    Create the rotating file handler.

    Log rotation avoids generating multi-GB log files during long
    processing jobs.
    """

    logfile = log_directory / "pipeline.log"

    handler = RotatingFileHandler(
        filename=logfile,
        mode="a",
        maxBytes=20 * 1024 * 1024,      # 20 MB
        backupCount=10,
        encoding="utf-8",
    )

    handler.setLevel(logging.INFO)

    handler.setFormatter(
        logging.Formatter(
            fmt=_LOG_FORMAT,
            datefmt=_DATE_FORMAT,
        )
    )

    return handler


def get_logger(name: str | None = None) -> logging.Logger:
    """
    Return a configured logger.

    Parameters
    ----------
    name:
        Optional module name.

    Returns
    -------
    logging.Logger
    """

    logger_name = _LOGGER_NAME if name is None else f"{_LOGGER_NAME}.{name}"

    logger = logging.getLogger(logger_name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    logger.addHandler(_build_console_handler())
    logger.addHandler(_build_file_handler(CONFIG.log_dir))

    logger.propagate = False

    return logger


# ----------------------------------------------------------------------
# Default application logger
# ----------------------------------------------------------------------

logger = get_logger()