"""Central logging setup for the backend."""

from __future__ import annotations

import logging

from config.settings import settings

LOG_FORMAT = "%(levelname)s | %(name)s | %(message)s"
QUIET_LOGGERS = ("httpx", "httpcore", "openai", "huggingface_hub")  # one INFO line per request is noise

_configured = False


def get_logger(name: str) -> logging.Logger:
    """Return a logger after making sure backend logging is set up (once)."""
    global _configured
    if not _configured:
        level = logging.getLevelName(settings.log_level.upper())
        logging.basicConfig(level=level if isinstance(level, int) else logging.INFO, format=LOG_FORMAT)
        for logger_name in QUIET_LOGGERS:
            logging.getLogger(logger_name).setLevel(logging.WARNING)
        _configured = True
    return logging.getLogger(name)
