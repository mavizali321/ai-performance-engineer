import logging

from backend.app.core.config import get_settings
from backend.app.core.logging import configure_logging


def test_configure_logging_applies_settings_log_level() -> None:
    configure_logging()
    expected_level = logging.getLevelName(get_settings().log_level.upper())
    assert logging.getLogger().level == expected_level
    assert logging.getLogger().handlers, "expected at least one handler to be configured"
