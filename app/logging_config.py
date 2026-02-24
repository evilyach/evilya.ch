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

    settings.log_dir.mkdir(exist_ok=True)

    file_handler = logging.handlers.RotatingFileHandler(
        settings.log_dir / settings.log_file,
        maxBytes=settings.log_max_bytes,
        backupCount=settings.log_backup_count,
        encoding="utf-8",
    )
    file_handler.setFormatter(
        logging.Formatter(settings.log_format, datefmt=settings.log_date_format)
    )
    root.addHandler(file_handler)

    log_level = int(settings.log_level)
    root.setLevel(log_level)

    # SQLAlchemy engine level is always one step above global, capped at ERROR
    logging.getLogger("sqlalchemy.engine").setLevel(min(log_level + 10, logging.ERROR))
