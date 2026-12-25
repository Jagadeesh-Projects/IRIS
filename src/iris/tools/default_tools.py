
import logging

from iris.tools.tool_manager import ToolManager
from iris.tools.calculator import Calculator
from iris.tools.datetime_tool import DateTimeTool
from iris.tools.file_manager import FileManager
from iris.tools.application_launcher import ApplicationLauncher


logger = logging.getLogger(__name__)


class DefaultTools:

    def __init__(self, tool_manager: ToolManager):

        if tool_manager is None:
            raise ValueError("Tool Manager is required.")

        self.tool_manager = tool_manager

        self.calculator = Calculator()
        self.datetime_tool = DateTimeTool()
        self.file_manager = FileManager()
        self.application_launcher = ApplicationLauncher()

        self.register_tools()

    def register_tools(self):

        self.tool_manager.register_tool(
            name="calculator",
            description="Performs mathematical calculations.",
            function=self.calculator.calculate,
            parameters={
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression."
                }
            }
        )

        self.tool_manager.register_tool(
            name="get_current_datetime",
            description="Gets current date, time, day and timezone.",
            function=self.datetime_tool.get_current_datetime
        )

        self.tool_manager.register_tool(
            name="get_current_date",
            description="Gets today's date.",
            function=self.datetime_tool.get_current_date
        )

        self.tool_manager.register_tool(
            name="get_current_time",
            description="Gets current local time.",
            function=self.datetime_tool.get_current_time
        )

        self.tool_manager.register_tool(
            name="list_files",
            description="Lists files in IRIS documents.",
            function=self.file_manager.list_files
        )

        self.tool_manager.register_tool(
            name="search_files",
            description="Searches filenames in IRIS documents.",
            function=self.file_manager.search_files
        )

        self.tool_manager.register_tool(
            name="read_file",
            description="Reads UTF-8 text files in IRIS documents.",
            function=self.file_manager.read_file
        )

        self.tool_manager.register_tool(
            name="open_application",
            description="Opens an approved desktop application.",
            function=self.application_launcher.open_application,
            parameters={
                "application_name": {
                    "type": "string",
                    "description": "Approved application name."
                }
            },
            requires_confirmation=True
        )

        logger.info("Default tools registered.")

    def get_registered_tools(self):

        return self.tool_manager.list_tools()
