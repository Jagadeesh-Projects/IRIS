from iris.infrastructure.logging_config import (
    setup_logging,
    get_logger
)


def test_logger_creation():

    setup_logging()

    logger = get_logger("IRIS.TEST")

    assert logger.name == "IRIS.TEST"


def test_logging_file_creation():

    setup_logging()

    logger = get_logger("IRIS.TEST")

    logger.info("Testing IRIS logging")

    from iris.infrastructure.settings import settings

    log_file = settings.LOG_DIRECTORY / "iris.log"

    assert log_file.exists()