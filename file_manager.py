
import os
from pathlib import Path


class FileManager:
    def __init__(self):
        home = Path.home()

        self.allowed_folders = [
                home / "OneDrive" / "Desktop",
                home / "OneDrive" / "Documents",
                home / "Downloads",
                home / "OneDrive" / "Desktop" / "Voice_Assistant"
            ]

        self.blocked_folders = {
            ".venv",
            "venv",
            "__pycache__",
            ".git",
            "node_modules"
        }

        self.max_results = 30

    def get_allowed_folders(self):
        return [
            folder.resolve()
            for folder in self.allowed_folders
            if folder.exists() and folder.is_dir()
        ]

    def is_allowed(self, path):
        try:
            resolved_path = path.resolve()

            for folder in self.get_allowed_folders():
                try:
                    resolved_path.relative_to(folder)
                    return True
                except ValueError:
                    continue

            return False

        except (OSError, RuntimeError):
            return False

    def _search(self, matcher):
        results = []

        for folder in self.get_allowed_folders():
            for root, dirs, files in os.walk(folder, followlinks=False):

                dirs[:] = [
                    d for d in dirs
                    if d.lower() not in self.blocked_folders
                ]

                for name in files:
                    file_path = Path(root) / name

                    if matcher(file_path) and self.is_allowed(file_path):
                        results.append(file_path)

                        if len(results) >= self.max_results:
                            return results

        return results

    def _format_results(self, results):
        if not results:
            return "I couldn't find matching files in your approved folders."

        output = [f"I found {len(results)} matching file(s):"]

        for index, path in enumerate(results, start=1):
            output.append(
                f"{index}. {path.name} - {path.parent}"
            )

        return "\n".join(output)

    def search_files(self, filename):
        filename = filename.strip().strip('"').strip("'")

        if not filename:
            return "Please tell me the file name."

        search_name = Path(filename).stem.lower()

        results = self._search(
            lambda path: search_name in path.stem.lower()
        )

        return self._format_results(results)

    def search_by_extension(self, extension):
        extension = extension.strip().strip('"').strip("'").lower()

        if not extension:
            return "Please tell me the file type."

        if not extension.startswith("."):
            extension = "." + extension

        results = self._search(
            lambda path: path.suffix.lower() == extension
        )

        return self._format_results(results)

    def open_file(self, filename):
        filename = filename.strip().strip('"').strip("'")

        if not filename:
            return "Please tell me which file to open."

        search_name = Path(filename).stem.lower()

        matches = self._search(
            lambda path: path.stem.lower() == search_name
        )

        if not matches:
            return "I couldn't find that file."

        if len(matches) > 1:
            locations = "\n".join(
                str(path) for path in matches[:10]
            )

            return (
                "I found multiple matching files. "
                "Please specify the folder:\n" + locations
            )

        try:
            os.startfile(str(matches[0]))
            return f"Opening {matches[0].name}."

        except OSError as error:
            return f"Unable to open the file: {error}"
