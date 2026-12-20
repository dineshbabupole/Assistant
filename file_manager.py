
import os
from pathlib import Path
import pygetwindow as gw

class FileManager:
    def __init__(self):
        home = Path.home()

        self.allowed_folders = [
                home / "OneDrive" / "Desktop",
                home / "OneDrive" / "Documents",
                Path(r"D:\Users\VINEETH\Downloads"),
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
    
    # ======================================
    # DETECT ACTIVE DOCUMENT
    # ======================================

    
    def get_active_document(self):

        supported_extensions = {
            ".pdf", ".docx", ".txt",
            ".py", ".java", ".js", ".html",
            ".css", ".json", ".xml", ".sql",
            ".md", ".c", ".cpp"
        }

        try:
            window = gw.getActiveWindow()

            if window is None:
                return None, "No active window found."

            title = window.title.strip()

            print(f"\nActive window: {title}")

            # Extract possible filenames from the title.
            candidates = []

            for part in title.split(" - "):

                part = part.strip()

                if Path(part).suffix.lower() in supported_extensions:
                    candidates.append(part)

            if not candidates:
                return None, "No supported document filename found in the window title."

            filename = candidates[0].casefold()

            matches = self._search(
                lambda path: (
                    path.name.casefold() == filename
                    and path.suffix.lower() in supported_extensions
                )
            )

            if not matches:
                return (
                    None,
                    f"I found the document name '{candidates[0]}' "
                    "in the window title, but couldn't find it "
                    "inside your approved folders."
                )

            if len(matches) > 1:

                locations = "\n".join(
                    str(path) for path in matches[:10]
                )

                return None, (
                    "Multiple files have the same name:\n" + locations
                )

            document = matches[0]

            return document, f"Active document detected: {document.name}"

        except Exception as error:

            return None, f"Detection failed: {error}"

