
import pytest

from iris.tools.file_manager import (
    FileManager,
    FileManagerError
)


@pytest.fixture
def file_manager(tmp_path):

    documents = tmp_path / "documents"
    documents.mkdir()

    (documents / "notes.txt").write_text(
        "IRIS is a personal AI assistant.",
        encoding="utf-8"
    )

    (documents / "python.txt").write_text(
        "Python programming language.",
        encoding="utf-8"
    )

    return FileManager(documents)


def test_initialization(file_manager):
    assert file_manager is not None


def test_list_files(file_manager):

    files = file_manager.list_files()

    names = [item["name"] for item in files]

    assert "notes.txt" in names
    assert "python.txt" in names


def test_read_file(file_manager):

    content = file_manager.read_file("notes.txt")

    assert content == "IRIS is a personal AI assistant."


def test_search_by_filename(file_manager):

    results = file_manager.search_files("python")

    assert len(results) == 1
    assert results[0]["name"] == "python.txt"


def test_search_no_results(file_manager):

    results = file_manager.search_files("unknown")

    assert results == []


def test_search_empty_query(file_manager):

    with pytest.raises(FileManagerError):
        file_manager.search_files("")


def test_read_missing_file(file_manager):

    with pytest.raises(FileManagerError):
        file_manager.read_file("missing.txt")


def test_reject_parent_directory(file_manager):

    with pytest.raises(FileManagerError):
        file_manager.read_file("../secret.txt")


def test_reject_absolute_path(file_manager, tmp_path):

    outside_file = tmp_path / "secret.txt"
    outside_file.write_text("Private data", encoding="utf-8")

    with pytest.raises(FileManagerError):
        file_manager.read_file(str(outside_file))


def test_reject_large_file(file_manager):

    large_file = file_manager.root / "large.txt"

    large_file.write_text(
        "A" * (FileManager.MAX_FILE_SIZE + 1),
        encoding="utf-8"
    )

    with pytest.raises(FileManagerError):
        file_manager.read_file("large.txt")


def test_list_subdirectory(file_manager):

    folder = file_manager.root / "reports"
    folder.mkdir()

    (folder / "report.txt").write_text(
        "Monthly report",
        encoding="utf-8"
    )

    files = file_manager.list_files("reports")

    assert len(files) == 1
    assert files[0]["name"] == "report.txt"
