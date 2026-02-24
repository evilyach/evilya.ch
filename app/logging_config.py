import logging
import logging.handlers

from app.config import settings


def configure_logging() -> None:
    """Set up rotating file + console logging for the application.

    Safe to call multiple times (e.g. on uvicorn --reload): subsequent calls
    are no-ops if a RotatingFileHandler is already attached to the root logger.
    """
    root = logging.getLogger()

    # Avoid duplicate handlers on hot-reload
    if any(isinstance(h, logging.handlers.RotatingFileHandler) for h in root.handlers):
        return

    log = settings.log
    log.dir.mkdir(exist_ok=True)

    file_handler = logging.handlers.RotatingFileHandler(
        log.dir / log.file,
        maxBytes=log.max_bytes,
        backupCount=log.backup_count,
        encoding="utf-8",
    )
    file_handler.setFormatter(logging.Formatter(log.format, datefmt=log.date_format))
    root.addHandler(file_handler)

    log_level = int(log.level)
    root.setLevel(log_level)

    # SQLAlchemy engine level is always one step above global, capped at ERROR
    logging.getLogger("sqlalchemy.engine").setLevel(min(log_level + 10, logging.ERROR))
