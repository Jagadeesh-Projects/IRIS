
import logging
from logging.handlers import RotatingFileHandler

from iris.infrastructure.settings import settings


def setup_logging():

    log_file = settings.LOG_DIRECTORY / "iris.log"

    # Create file handler
    file_handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )

    # Create console handler
    console_handler = logging.StreamHandler()

    # Define log format
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Configure root logger
    root_logger = logging.getLogger()

    root_logger.setLevel(
        logging.DEBUG if settings.DEBUG else logging.INFO
    )

    root_logger.handlers.clear()

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)


def get_logger(name: str):

    return logging.getLogger(name)
