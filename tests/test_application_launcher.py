
import pytest
from unittest.mock import patch, MagicMock

from iris.tools.application_launcher import (
    ApplicationLauncher,
    ApplicationLauncherError
)


@pytest.fixture
def launcher():
    return ApplicationLauncher()


def test_initialization(launcher):

    assert launcher is not None


def test_list_applications(launcher):

    applications = launcher.list_applications()

    assert "notepad" in applications
    assert "calculator" in applications
    assert "paint" in applications


def test_supported_application(launcher):

    assert launcher.is_supported("notepad")


def test_unsupported_application(launcher):

    assert not launcher.is_supported("unknown")


def test_reject_unsupported_application(launcher):

    with pytest.raises(ApplicationLauncherError):
        launcher.open_application("unknown")


def test_reject_non_string(launcher):

    with pytest.raises(ApplicationLauncherError):
        launcher.open_application(123)


@patch("iris.tools.application_launcher.subprocess.Popen")
@patch("iris.tools.application_launcher.shutil.which")
def test_open_application(mock_which, mock_popen, launcher):

    mock_which.return_value = "C:\\Windows\\System32\\notepad.exe"

    mock_process = MagicMock()
    mock_process.pid = 1234

    mock_popen.return_value = mock_process

    result = launcher.open_application("notepad")

    assert result["success"] is True
    assert result["application"] == "notepad"
    assert result["process_id"] == 1234

    mock_popen.assert_called_once()


@patch("iris.tools.application_launcher.shutil.which")
def test_application_not_installed(mock_which, launcher):

    mock_which.return_value = None

    with pytest.raises(ApplicationLauncherError):
        launcher.open_application("notepad")


def test_case_insensitive_application_name(launcher):

    assert launcher.is_supported("NOTEPAD")
