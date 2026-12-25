
import html
import logging
from pathlib import Path

from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QLabel,
    QMessageBox,
    QListWidget,
    QListWidgetItem,
    QInputDialog,
    QFrame,
    QFileDialog
)

from iris.core.orchestrator import Orchestrator
from iris.rag.ingestion_service import DocumentIngestionService


logger = logging.getLogger(__name__)


# =============================================================
# BACKGROUND WORKER
# =============================================================

class ChatWorker(QThread):

    response_ready = Signal(str)
    confirmation_required = Signal(str)
    error_occurred = Signal(str)

    def __init__(
        self,
        orchestrator,
        user_input=None,
        operation="request",
        approved=None,
        additional_context=None
    ):

        super().__init__()

        self.orchestrator = orchestrator
        self.user_input = user_input
        self.operation = operation
        self.approved = approved
        self.additional_context = additional_context or {}

    def run(self):

        try:

            if self.operation == "request":

                response = self.orchestrator.process_request(
                    self.user_input,
                    additional_context=self.additional_context
                )

                tool_engine = getattr(
                    self.orchestrator,
                    "tool_calling_engine",
                    None
                )

                pending_call = getattr(
                    tool_engine,
                    "pending_tool_call",
                    None
                )

                if pending_call:
                    self.confirmation_required.emit(str(response))
                else:
                    self.response_ready.emit(str(response))

            elif self.operation == "approval":

                response = self.orchestrator.approve_pending_tool(
                    self.approved
                )

                self.response_ready.emit(str(response))

            else:

                raise ValueError(
                    f"Unknown worker operation: {self.operation}"
                )

        except Exception as error:

            logger.exception("Chat worker failed.")

            self.error_occurred.emit(str(error))


class DocumentIngestionWorker(QThread):

    ingestion_completed = Signal(object)
    ingestion_failed = Signal(str)

    def __init__(self, file_path, service=None):
        super().__init__()
        self.file_path = file_path
        self.service = service

    def run(self):
        try:
            service = self.service or DocumentIngestionService()
            result = service.ingest(self.file_path)
            self.ingestion_completed.emit(result)
        except Exception as error:
            logger.exception("Document ingestion worker failed.")
            self.ingestion_failed.emit(str(error))


# =============================================================
# CHAT VIEW
# =============================================================

class ChatView(QWidget):

    def __init__(self, orchestrator=None):

        super().__init__()

        self.orchestrator = orchestrator or Orchestrator()

        self.worker = None
        self.ingestion_worker = None

        # The selected document is scoped to the current conversation.
        self.active_document_id = None
        self.active_document_name = None

        self._confirmation_pending = False
        self._confirmation_message = ""

        self.setup_ui()
        self.apply_styles()

        self.refresh_conversation_list()
        self.load_active_conversation()

        logger.info("Advanced IRIS Chat View initialized.")

    # ---------------------------------------------------------
    # UI SETUP
    # ---------------------------------------------------------

    def setup_ui(self):

        root_layout = QHBoxLayout(self)

        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ================= SIDEBAR =================

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(280)

        sidebar_layout = QVBoxLayout(self.sidebar)

        sidebar_layout.setContentsMargins(16, 22, 16, 18)
        sidebar_layout.setSpacing(14)

        # Logo
        self.logo_label = QLabel("IRIS")
        self.logo_label.setObjectName("logo")

        self.logo_subtitle = QLabel(
            "PERSONAL AI ASSISTANT"
        )
        self.logo_subtitle.setObjectName("logo_subtitle")

        sidebar_layout.addWidget(self.logo_label)
        sidebar_layout.addWidget(self.logo_subtitle)

        # New chat button
        self.new_chat_button = QPushButton(
            "+  New Chat"
        )

        self.new_chat_button.setObjectName("new_chat_button")

        self.new_chat_button.clicked.connect(
            self.create_new_chat
        )

        sidebar_layout.addWidget(self.new_chat_button)

        # Search
        self.search_input = QLineEdit()

        self.search_input.setPlaceholderText(
            "Search conversations..."
        )

        self.search_input.textChanged.connect(
            self.refresh_conversation_list
        )

        sidebar_layout.addWidget(self.search_input)

        # History heading
        self.history_label = QLabel(
            "YOUR CONVERSATIONS"
        )

        self.history_label.setObjectName("section_label")

        sidebar_layout.addWidget(self.history_label)

        # Conversation list
        self.conversation_list = QListWidget()

        self.conversation_list.setObjectName(
            "conversation_list"
        )

        self.conversation_list.itemClicked.connect(
            self.open_selected_conversation
        )

        sidebar_layout.addWidget(
            self.conversation_list,
            1
        )

        # Rename and delete buttons
        management_layout = QHBoxLayout()

        self.rename_button = QPushButton("Rename")
        self.delete_button = QPushButton("Delete")

        self.rename_button.clicked.connect(
            self.rename_active_chat
        )

        self.delete_button.clicked.connect(
            self.delete_active_chat
        )

        management_layout.addWidget(self.rename_button)
        management_layout.addWidget(self.delete_button)

        sidebar_layout.addLayout(management_layout)

        # Sidebar footer
        self.sidebar_footer = QLabel(
            "IRIS  •  Local AI Assistant"
        )

        self.sidebar_footer.setObjectName(
            "sidebar_footer"
        )

        sidebar_layout.addWidget(self.sidebar_footer)

        root_layout.addWidget(self.sidebar)

        # ================= CHAT PANEL =================

        self.chat_panel = QFrame()
        self.chat_panel.setObjectName("chat_panel")

        chat_layout = QVBoxLayout(self.chat_panel)

        chat_layout.setContentsMargins(28, 22, 28, 22)
        chat_layout.setSpacing(16)

        # Header
        header_layout = QHBoxLayout()

        header_text_layout = QVBoxLayout()

        self.current_chat_label = QLabel("New Chat")
        self.current_chat_label.setObjectName(
            "current_chat_label"
        )

        self.subtitle_label = QLabel(
            "Your intelligent personal assistant"
        )

        self.subtitle_label.setObjectName(
            "chat_subtitle"
        )

        header_text_layout.addWidget(
            self.current_chat_label
        )

        header_text_layout.addWidget(
            self.subtitle_label
        )

        header_layout.addLayout(header_text_layout)

        header_layout.addStretch()

        self.status_label = QLabel("●  Online")
        self.status_label.setObjectName("status")

        header_layout.addWidget(self.status_label)

        chat_layout.addLayout(header_layout)

        # Chat display
        self.chat_display = QTextEdit()

        self.chat_display.setReadOnly(True)

        self.chat_display.setPlaceholderText(
            "Start a conversation with IRIS..."
        )

        chat_layout.addWidget(
            self.chat_display,
            1
        )

        # Input area
        input_layout = QHBoxLayout()

        input_layout.setSpacing(12)

        self.message_input = QLineEdit()

        self.message_input.setPlaceholderText(
            "Message IRIS..."
        )

        self.message_input.returnPressed.connect(
            self.send_message
        )

        self.upload_button = QPushButton("＋ Upload")
        self.upload_button.setToolTip(
            "Upload a PDF, DOCX, TXT, or Markdown document"
        )
        self.upload_button.clicked.connect(
            self.upload_document
        )

        self.send_button = QPushButton("Send")

        self.send_button.clicked.connect(
            self.send_message
        )

        input_layout.addWidget(
            self.message_input,
            1
        )

        input_layout.addWidget(self.upload_button)
        input_layout.addWidget(self.send_button)

        chat_layout.addLayout(input_layout)

        root_layout.addWidget(
            self.chat_panel,
            1
        )

        self.message_input.setFocus()

    # ---------------------------------------------------------
    # STYLING
    # ---------------------------------------------------------

    def apply_styles(self):

        self.setStyleSheet("""
            QWidget {
                background-color: #10111B;
                color: #F1F1F7;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QFrame#sidebar {
                background-color: #151624;
                border-right: 1px solid #292A3B;
            }

            QFrame#chat_panel {
                background-color: #10111B;
            }

            QLabel#logo {
                color: #A78BFA;
                font-size: 32px;
                font-weight: bold;
            }

            QLabel#logo_subtitle {
                color: #85869E;
                font-size: 9px;
                letter-spacing: 2px;
            }

            QLabel#section_label {
                color: #85869E;
                font-size: 10px;
                font-weight: bold;
                padding-top: 8px;
            }

            QLabel#current_chat_label {
                color: #F1F1F7;
                font-size: 21px;
                font-weight: bold;
            }

            QLabel#chat_subtitle {
                color: #85869E;
                font-size: 12px;
            }

            QLabel#status {
                color: #34D399;
                font-size: 12px;
                padding: 8px;
            }

            QLabel#sidebar_footer {
                color: #77788D;
                font-size: 10px;
                padding-top: 10px;
            }

            QListWidget {
                background-color: transparent;
                border: none;
                outline: none;
                color: #D5D5E3;
                padding: 3px;
            }

            QListWidget::item {
                background-color: #1C1D2D;
                border: 1px solid transparent;
                border-radius: 8px;
                padding: 12px 9px;
                margin-bottom: 6px;
            }

            QListWidget::item:hover {
                background-color: #29283D;
            }

            QListWidget::item:selected {
                background-color: #30254B;
                border: 1px solid #7652B5;
                color: white;
            }

            QTextEdit {
                background-color: #191A29;
                color: #F1F1F7;
                border: 1px solid #303147;
                border-radius: 14px;
                padding: 18px;
                font-size: 14px;
            }

            QLineEdit {
                background-color: #202132;
                color: white;
                border: 1px solid #383950;
                border-radius: 10px;
                padding: 12px;
                font-size: 13px;
            }

            QLineEdit:focus {
                border: 1px solid #8B5CF6;
            }

            QPushButton {
                background-color: #292A3C;
                color: #E5E5F0;
                border: 1px solid #383950;
                border-radius: 9px;
                padding: 10px 14px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #39304F;
                border: 1px solid #8B5CF6;
            }

            QPushButton:disabled {
                background-color: #292A32;
                color: #777777;
            }

            QPushButton#new_chat_button {
                background-color: #7C3AED;
                color: white;
                border: none;
                padding: 13px;
                font-size: 13px;
            }

            QPushButton#new_chat_button:hover {
                background-color: #6D28D9;
            }
        """)

    # ---------------------------------------------------------
    # HTML MESSAGE DISPLAY
    # ---------------------------------------------------------

    @staticmethod
    def escape_html(value):

        return html.escape(
            str(value)
        ).replace("\n", "<br>")

    def append_message(self, role, content):

        safe_content = self.escape_html(content)

        if role == "user":

            self.chat_display.append(
                f"""
                <div style='margin-top:14px;'>
                    <b style='color:#A78BFA;'>You</b><br>
                    <span style='color:#F1F1F7;'>
                        {safe_content}
                    </span>
                </div>
                """
            )

        else:

            self.chat_display.append(
                f"""
                <div style='margin-top:18px;'>
                    <b style='color:#34D399;'>IRIS</b><br>
                    <span style='color:#F1F1F7;'>
                        {safe_content}
                    </span>
                </div>
                """
            )

        self.chat_display.verticalScrollBar().setValue(
            self.chat_display.verticalScrollBar().maximum()
        )

    # ---------------------------------------------------------
    # CONVERSATION SIDEBAR
    # ---------------------------------------------------------

    def refresh_conversation_list(self, *args):

        self.conversation_list.clear()

        query = self.search_input.text().strip()

        if query:

            results = self.orchestrator.search_chats(query)

            # Show each conversation only once.
            conversations = {}

            for result in results:

                conversation_id = result["conversation_id"]

                if conversation_id not in conversations:

                    conversations[conversation_id] = result

            for conversation_id, result in conversations.items():

                title = result.get("title", "New Chat")

                snippet = result.get("content", "")

                item = QListWidgetItem(
                    f"{title}\n{snippet[:55]}"
                )

                item.setData(
                    Qt.ItemDataRole.UserRole,
                    conversation_id
                )

                item.setToolTip(snippet)

                self.conversation_list.addItem(item)

        else:

            conversations = (
                self.orchestrator.get_all_conversations()
            )

            for conversation in conversations:

                title = conversation.get(
                    "title",
                    "New Chat"
                )

                item = QListWidgetItem(title)

                item.setData(
                    Qt.ItemDataRole.UserRole,
                    conversation["id"]
                )

                item.setToolTip(
                    conversation.get("last_message") or title
                )

                self.conversation_list.addItem(item)

        # Restore current selection.
        active = self.orchestrator.get_active_conversation()

        if active:

            active_id = active["id"]

            for index in range(
                self.conversation_list.count()
            ):

                item = self.conversation_list.item(index)

                if item.data(
                    Qt.ItemDataRole.UserRole
                ) == active_id:

                    item.setSelected(True)

                    break

        if self.conversation_list.count() == 0:

            empty_item = QListWidgetItem(
                "No matching conversations"
                if query
                else "No conversations yet"
            )

            empty_item.setFlags(
                Qt.ItemFlag.NoItemFlags
            )

            self.conversation_list.addItem(empty_item)

    def open_selected_conversation(self, item):

        conversation_id = item.data(
            Qt.ItemDataRole.UserRole
        )

        if conversation_id is None:
            return

        try:

            self.orchestrator.switch_conversation(
                conversation_id
            )

            self.clear_active_document()

            self.search_input.clear()

            self.load_active_conversation()

            self.refresh_conversation_list()

            self.status_label.setText("●  Online")

        except Exception as error:

            logger.exception(
                "Unable to open conversation."
            )

            self.display_error(str(error))

    def load_active_conversation(self):

        conversation = (
            self.orchestrator.get_active_conversation()
        )

        self.chat_display.clear()

        if conversation is None:

            self.current_chat_label.setText("New Chat")

            return

        self.current_chat_label.setText(
            conversation["title"]
        )

        # Load all saved messages, not only the limited
        # in-memory ContextEngine history.
        messages = (
            self.orchestrator.conversation_manager.get_messages()
        )

        for message in messages:

            self.append_message(
                message["role"],
                message["content"]
            )

    # ---------------------------------------------------------
    # CREATE / RENAME / DELETE
    # ---------------------------------------------------------

    def create_new_chat(self):

        try:

            self.orchestrator.create_conversation(
                "New Chat"
            )

            self.clear_active_document()

            self.search_input.clear()

            self.chat_display.clear()

            self.current_chat_label.setText("New Chat")

            self.refresh_conversation_list()

            self.status_label.setText("●  New conversation")

            self.message_input.setFocus()

        except Exception as error:

            self.display_error(str(error))

    def rename_active_chat(self):

        conversation = (
            self.orchestrator.get_active_conversation()
        )

        if conversation is None:
            return

        new_title, accepted = QInputDialog.getText(
            self,
            "Rename Conversation",
            "Enter a new conversation title:",
            QLineEdit.EchoMode.Normal,
            conversation["title"]
        )

        if not accepted:
            return

        try:

            renamed = self.orchestrator.rename_conversation(
                new_title
            )

            if renamed:

                self.current_chat_label.setText(
                    new_title.strip()
                )

                self.refresh_conversation_list()

        except Exception as error:

            self.display_error(str(error))

    def delete_active_chat(self):

        conversation = (
            self.orchestrator.get_active_conversation()
        )

        if conversation is None:
            return

        answer = QMessageBox.question(
            self,
            "Delete Conversation",
            (
                f"Delete '{conversation['title']}'?\n\n"
                "This will permanently delete its messages."
            ),
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:

            self.orchestrator.delete_conversation(
                conversation["id"]
            )

            # Ensure there is always an active chat.
            if self.orchestrator.get_active_conversation() is None:

                self.orchestrator.create_conversation()

            self.load_active_conversation()

            self.refresh_conversation_list()

        except Exception as error:

            self.display_error(str(error))

    # ---------------------------------------------------------
    # WORKER MANAGEMENT
    # ---------------------------------------------------------

    def set_busy(self, busy):

        self.send_button.setEnabled(not busy)
        self.upload_button.setEnabled(not busy)
        self.message_input.setEnabled(not busy)

        self.new_chat_button.setEnabled(not busy)
        self.search_input.setEnabled(not busy)

        self.conversation_list.setEnabled(not busy)

        self.rename_button.setEnabled(not busy)
        self.delete_button.setEnabled(not busy)

    def connect_worker_signals(self):

        self.worker.response_ready.connect(
            self.display_response
        )

        self.worker.confirmation_required.connect(
            self.handle_confirmation_required
        )

        self.worker.error_occurred.connect(
            self.display_error
        )

        self.worker.finished.connect(
            self.request_finished
        )

    # ---------------------------------------------------------
    # DOCUMENT UPLOAD / INGESTION
    # ---------------------------------------------------------

    def upload_document(self):

        if self.worker is not None and self.worker.isRunning():
            return

        if (
            self.ingestion_worker is not None
            and self.ingestion_worker.isRunning()
        ):
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Upload Document to IRIS",
            "",
            (
                "Supported Documents "
                "(*.pdf *.docx *.txt *.md);;"
                "PDF Files (*.pdf);;"
                "Word Documents (*.docx);;"
                "Text Files (*.txt);;"
                "Markdown Files (*.md)"
            ),
        )

        if not file_path:
            return

        self.set_busy(True)
        self.status_label.setText("●  Indexing document...")
        self.append_message(
            "assistant",
            f"Uploading and indexing: {Path(file_path).name}",
        )

        self.ingestion_worker = DocumentIngestionWorker(file_path)
        self.ingestion_worker.ingestion_completed.connect(
            self.document_ingestion_completed
        )
        self.ingestion_worker.ingestion_failed.connect(
            self.document_ingestion_failed
        )
        self.ingestion_worker.finished.connect(
            self.document_ingestion_finished
        )
        self.ingestion_worker.start()

    def document_ingestion_completed(self, result):

        self.active_document_id = result.document_id
        self.active_document_name = result.file_name

        self.append_message(
            "assistant",
            (
                f"Document indexed successfully: {result.file_name}\n"
                f"Chunks stored: {result.chunk_count}\n"
                f"Words: {result.word_count:,}\n\n"
                "You can now ask questions about this document."
            ),
        )

        self.status_label.setText(
            f"●  Document ready: {result.file_name}"
        )

    def clear_active_document(self):

        self.active_document_id = None
        self.active_document_name = None

    def document_ingestion_failed(self, error):

        self.append_message(
            "assistant",
            f"Document indexing failed: {error}",
        )

        self.status_label.setText("●  Document indexing failed")

    def document_ingestion_finished(self):

        self.set_busy(False)
        self.message_input.setFocus()

        if self.status_label.text() == "●  Indexing document...":
            self.status_label.setText("●  Online")

        self.ingestion_worker = None

    # ---------------------------------------------------------
    # SEND MESSAGE
    # ---------------------------------------------------------

    def send_message(self):

        user_input = self.message_input.text().strip()

        if not user_input:
            return

        if self.worker is not None and self.worker.isRunning():
            return

        self.append_message("user", user_input)

        self.message_input.clear()

        self.status_label.setText("●  IRIS is thinking...")

        self.set_busy(True)

        self._confirmation_pending = False
        self._confirmation_message = ""

        self.worker = ChatWorker(
            orchestrator=self.orchestrator,
            user_input=user_input,
            operation="request",
            additional_context={
                "use_rag": self.active_document_id is not None,
                "document_id": self.active_document_id,
                "document_name": self.active_document_name
            }
        )

        self.connect_worker_signals()

        self.worker.start()

    # ---------------------------------------------------------
    # TOOL CONFIRMATION
    # ---------------------------------------------------------

    def handle_confirmation_required(self, message):

        self._confirmation_pending = True

        self._confirmation_message = message

        self.status_label.setText(
            "●  Waiting for your permission..."
        )

    def show_confirmation_dialog(self):

        dialog = QMessageBox(self)

        dialog.setWindowTitle(
            "IRIS - Permission Required"
        )

        dialog.setIcon(
            QMessageBox.Icon.Question
        )

        dialog.setText(
            "IRIS wants to execute an action that requires approval."
        )

        dialog.setInformativeText(
            f"{self._confirmation_message}\n\n"
            "Do you want to allow this action?"
        )

        dialog.setStandardButtons(
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        dialog.setDefaultButton(
            QMessageBox.StandardButton.No
        )

        return dialog.exec()

    def process_approval(self, approved):

        self.status_label.setText(
            "●  Executing approved action..."
            if approved
            else "●  Rejecting action..."
        )

        self.set_busy(True)

        self.worker = ChatWorker(
            orchestrator=self.orchestrator,
            operation="approval",
            approved=approved
        )

        self.connect_worker_signals()

        self.worker.start()

    # ---------------------------------------------------------
    # RESPONSES
    # ---------------------------------------------------------

    def display_response(self, response):

        self.append_message(
            "assistant",
            response
        )

        self.status_label.setText("●  Online")

    def display_error(self, error):

        self.append_message(
            "assistant",
            f"Error: {error}"
        )

        self.status_label.setText(
            "●  Something went wrong"
        )

    def request_finished(self):

        # A tool needs user approval.
        if self._confirmation_pending:

            self._confirmation_pending = False

            self.refresh_conversation_list()

            result = self.show_confirmation_dialog()

            approved = (
                result == QMessageBox.StandardButton.Yes
            )

            self.process_approval(approved)

            return

        self.set_busy(False)

        self.refresh_conversation_list()

        self.message_input.setFocus()

        self.status_label.setText("●  Online")

    # ---------------------------------------------------------
    # SHUTDOWN
    # ---------------------------------------------------------

    def shutdown(self):

        if self.worker is not None and self.worker.isRunning():

            logger.info(
                "Waiting for chat worker to finish."
            )

            self.worker.wait()

        if (
            self.ingestion_worker is not None
            and self.ingestion_worker.isRunning()
        ):

            logger.info(
                "Waiting for document ingestion worker to finish."
            )

            self.ingestion_worker.wait()
