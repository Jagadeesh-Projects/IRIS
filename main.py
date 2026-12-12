import sys

from PySide6.QtWidgets import QApplication

from iris.infrastructure.logging_config import (
    setup_logging,
    get_logger
)

from iris.infrastructure.settings import settings


def main():

    # Initialize logging
    setup_logging()

    logger = get_logger("IRIS")

    logger.info("Starting IRIS...")
    logger.info("Application version: %s", settings.APP_VERSION)

    try:

        app = QApplication(sys.argv)

        app.setApplicationName(settings.APP_NAME)

        logger.info("Desktop application initialized")

        # Main window will be connected here
        from iris.desktop.main_window import IRISWindow

        window = IRISWindow()
        window.show()

        logger.info("IRIS window displayed successfully")

        exit_code = app.exec()

        logger.info("IRIS shutting down")

        sys.exit(exit_code)

    except Exception:

        logger.exception("IRIS startup failed")

        raise


if __name__ == "__main__":
    main()
