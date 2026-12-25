
import logging
from pathlib import Path

from iris.infrastructure.settings import settings


logger = logging.getLogger(__name__)


class FileManagerError(Exception):
    """Base exception for file manager errors."""


class FileManager:

    MAX_FILE_SIZE = 1_000_000
    MAX_SEARCH_RESULTS = 100

    def __init__(self, allowed_directory=None):

        if allowed_directory is None:
            allowed_directory = (
                settings.DATA_DIRECTORY / "documents"
            )

        self.root = Path(allowed_directory).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

        logger.info(
            "File Manager initialized. Root: %s",
            self.root
        )

    def _resolve_path(self, relative_path=""):

        if not isinstance(relative_path, str):
            raise FileManagerError("Path must be a string.")

        requested = Path(relative_path)

        if requested.is_absolute():
            raise FileManagerError(
                "Absolute paths are not allowed."
            )

        resolved = (self.root / requested).resolve()

        if not resolved.is_relative_to(self.root):
            raise FileManagerError(
                "Access outside the documents directory is not allowed."
            )

        return resolved

    def list_files(self, directory=""):

        folder = self._resolve_path(directory)

        if not folder.is_dir():
            raise FileManagerError("Directory does not exist.")

        results = []

        for item in sorted(folder.iterdir()):
            if item.is_symlink():
                continue

            results.append({
                "name": item.name,
                "path": str(item.relative_to(self.root)),
                "type": "directory" if item.is_dir() else "file"
            })

        return results

    def search_files(self, query, directory=""):

        if not isinstance(query, str) or not query.strip():
            raise FileManagerError("Search query cannot be empty.")

        folder = self._resolve_path(directory)

        if not folder.is_dir():
            raise FileManagerError("Directory does not exist.")

        query = query.casefold()
        results = []

        for item in folder.rglob("*"):

            if item.is_symlink() or not item.is_file():
                continue

            if query in item.name.casefold():
                results.append({
                    "name": item.name,
                    "path": str(item.relative_to(self.root))
                })

            if len(results) >= self.MAX_SEARCH_RESULTS:
                break

        return results

    def read_file(self, file_path):

        path = self._resolve_path(file_path)

        if not path.is_file():
            raise FileManagerError("File does not exist.")

        if path.is_symlink():
            raise FileManagerError("Symbolic links are not allowed.")

        if path.stat().st_size > self.MAX_FILE_SIZE:
            raise FileManagerError(
                "File is too large to read. Maximum size is 1 MB."
            )

        try:
            content = path.read_text(encoding="utf-8")

        except UnicodeDecodeError as error:
            raise FileManagerError(
                "Only UTF-8 text files can be read."
            ) from error

        except OSError as error:
            raise FileManagerError(
                f"Unable to read file: {error}"
            ) from error

        logger.info(
            "File read successfully: %s",
            path.relative_to(self.root)
        )

        return content
