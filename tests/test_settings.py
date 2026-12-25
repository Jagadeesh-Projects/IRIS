from iris.infrastructure.settings import settings


def test_application_name():
    assert settings.APP_NAME == "IRIS"


def test_data_directory_exists():
    assert settings.DATA_DIRECTORY.exists()


def test_log_directory_exists():
    assert settings.LOG_DIRECTORY.exists()