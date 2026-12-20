
from pathlib import Path

class CodeAssistant:
    def __init__(self, jarvis_ai):
        self.ai = jarvis_ai
        self.project_dir = Path(__file__).resolve().parent

        self.allowed_extensions = {
            ".py", ".java", ".js", ".html",
            ".css", ".json", ".sql", ".txt",
            ".md", ".xml", ".yml", ".yaml"
        }

    def inspect_file(self, filename):
        try:
            filename = filename.strip().strip('"').strip("'")

            if not filename:
                return "Please tell me the file name."

            # Remove extension if the user provided one
            requested_name = Path(filename).stem.lower()

            # Search for matching file in project folder
            matches = [
                file for file in self.project_dir.rglob("*")
                if file.is_file()
                and file.suffix.lower() in self.allowed_extensions
                and file.stem.lower() == requested_name
                and not any(
                    part in {".venv", "venv", "__pycache__"}
                    for part in file.parts
                )
            ]

            if not matches:
                return f"I couldn't find a file named {requested_name}."

            if len(matches) > 1:
                names = ", ".join(
                    str(file.relative_to(self.project_dir))
                    for file in matches
                )
                return f"Multiple files found: {names}. Please specify the folder."

            file_path = matches[0].resolve()

            if not file_path.is_relative_to(self.project_dir):
                return "Access outside the project folder is not allowed."

            if file_path.stat().st_size > 100_000:
                return "This file is too large to inspect."

            source_code = file_path.read_text(encoding="utf-8")

            if not source_code.strip():
                return "This file is empty."

            prompt = f"""
You are Jarvis, an experienced software developer.

Analyze this source code.

FILE: {file_path.name}

SOURCE CODE:
{source_code}

Explain:
1. What this file does.
2. Important functions and classes.
3. How the code works.
4. Possible bugs.
5. Improvements.

Use simple English.
Do not invent missing code.
Do not claim you executed or tested the code.
Do not modify any files.
"""

            print(f"\nReading source file: {file_path.name}")
            return self.ai.ask(prompt)

        except UnicodeDecodeError:
            return "I couldn't read this file as UTF-8 text."

        except Exception as error:
            return f"File inspection failed: {error}"
