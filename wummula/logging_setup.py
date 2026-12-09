"""Logging that never records user text unless debug logging is explicitly on."""
from __future__ import annotations

import logging

logger = logging.getLogger("wummula")


def configure(debug_logging: bool) -> None:
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.DEBUG if debug_logging else logging.INFO)
    logger.propagate = False


def log_text(debug_logging: bool, label: str, text: str) -> None:
    """Log user/model text ONLY when debug logging is on (off by default)."""
    if debug_logging:
        logger.debug("%s: %s", label, text)
