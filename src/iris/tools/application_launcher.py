
import logging
import os
import subprocess
import shutil

from pathlib import Path


logger = logging.getLogger(__name__)


class ApplicationLauncherError(Exception):
    """Raised when application launching fails."""


class ApplicationLauncher:

    def __init__(self):

        self.applications = {
            "notepad": ["notepad.exe"],
            "calculator": ["calc.exe"],
            "paint": ["mspaint.exe"],
            "command_prompt": ["cmd.exe"],
            "powershell": ["powershell.exe"],
            "vscode": ["code"]
        }

        logger.info("Application Launcher initialized.")

    def list_applications(self):

        return list(self.applications.keys())

    def is_supported(self, application_name):

        return application_name.lower().strip() in self.applications

    def open_application(self, application_name):

        if not isinstance(application_name, str):
            raise ApplicationLauncherError(
                "Application name must be a string."
            )

        application_name = application_name.lower().strip()

        if application_name not in self.applications:
            raise ApplicationLauncherError(
                f"Application '{application_name}' is not supported."
            )

        command = self.applications[application_name]

        executable = command[0]

        if shutil.which(executable) is None:
            raise ApplicationLauncherError(
                f"Application '{application_name}' is not installed or not in PATH."
            )

        try:

            process = subprocess.Popen(
                command,
                shell=False,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            logger.info(
                "Application launched: %s",
                application_name
            )

            return {
                "success": True,
                "application": application_name,
                "process_id": process.pid,
                "message": f"{application_name} opened successfully."
            }

        except OSError as error:

            raise ApplicationLauncherError(
                f"Could not open {application_name}: {error}"
            ) from error
