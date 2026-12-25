
import logging

from PySide6.QtWidgets import QMainWindow

from iris.desktop.chat_view import ChatView
from iris.core.orchestrator import Orchestrator

logger = logging.getLogger(__name__)


class IRISWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            "IRIS - Personal AI Assistant"
        )

        self.resize(1100, 750)
        self.setMinimumSize(800, 600)

        self.orchestrator = Orchestrator()

        self.chat_view = ChatView(
            orchestrator=self.orchestrator
        )

        self.setCentralWidget(self.chat_view)

        logger.info("IRIS desktop window initialized.")

    def closeEvent(self, event):

        self.chat_view.shutdown()

        logger.info("IRIS desktop window closed.")

        event.accept()
