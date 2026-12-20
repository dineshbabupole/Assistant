
from pathlib import Path
from docx import Document


class DocumentEditor:

    TEXT_EXTENSIONS = {
        ".txt", ".py", ".java", ".js",
        ".html", ".css", ".json", ".xml",
        ".sql", ".md", ".c", ".cpp"
    }

    # ======================================
    # SAFE OUTPUT PATH
    # ======================================

    def _get_output_path(self, file_path):

        path = Path(file_path)

        output = path.with_name(
            f"{path.stem}_edited{path.suffix}"
        )

        counter = 1

        while output.exists():

            output = path.with_name(
                f"{path.stem}_edited_{counter}{path.suffix}"
            )

            counter += 1

        return output

    # ======================================
    # READ DOCUMENT
    # ======================================

    def _read_content(self, path):

        extension = path.suffix.lower()

        if extension == ".docx":

            document = Document(path)

            return "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

        if extension in self.TEXT_EXTENSIONS:

            try:
                return path.read_text(encoding="utf-8-sig")

            except UnicodeDecodeError:
                return path.read_text(encoding="cp1252")

        raise ValueError(
            f"Unsupported file type: {extension}"
        )

    # ======================================
    # SAVE DOCUMENT
    # ======================================

    def _save_content(self, original_path, content):

        output_path = self._get_output_path(original_path)

        if original_path.suffix.lower() == ".docx":

            document = Document(original_path)

            # Replace paragraph text while preserving
            # paragraph structure.
            paragraphs = document.paragraphs

            lines = content.split("\n")

            # Remove old paragraph content.
            for paragraph in paragraphs:
                paragraph.clear()

            # Add updated content.
            for index, line in enumerate(lines):

                if index < len(paragraphs):
                    paragraphs[index].add_run(line)

                else:
                    document.add_paragraph(line)

            document.save(output_path)

        else:

            output_path.write_text(
                content,
                encoding="utf-8"
            )

        return output_path

    # ======================================
    # ADD TEXT
    # ======================================

    def add_text(self, file_path, text):

        path = Path(file_path)

        if not path.exists() or not path.is_file():
            return False, "Document not found."

        if not text or not text.strip():
            return False, "No text was provided."

        try:

            extension = path.suffix.lower()

            if extension == ".docx":

                document = Document(path)
                document.add_paragraph(text)

                output_path = self._get_output_path(path)
                document.save(output_path)

            elif extension in self.TEXT_EXTENSIONS:

                content = self._read_content(path)

                updated = content.rstrip() + "\n\n" + text + "\n"

                output_path = self._get_output_path(path)

                output_path.write_text(
                    updated,
                    encoding="utf-8"
                )

            else:
                return False, "Unsupported document format."

            return True, f"Text added. Saved to: {output_path}"

        except Exception as error:
            return False, f"Add text failed: {error}"

    # ======================================
    # REPLACE TEXT
    # ======================================

    def replace_text(self, file_path, old_text, new_text):

        path = Path(file_path)

        if not path.exists() or not path.is_file():
            return False, "Document not found."

        if not old_text or not old_text.strip():
            return False, "Please provide the text to replace."

        try:

            content = self._read_content(path)

            if old_text not in content:
                return False, "The requested text was not found."

            updated_content = content.replace(
                old_text,
                new_text
            )

            output_path = self._save_content(
                path,
                updated_content
            )

            return True, (
                f"Text replaced successfully. "
                f"Saved to: {output_path}"
            )

        except Exception as error:
            return False, f"Replace failed: {error}"

    # ======================================
    # REMOVE TEXT
    # ======================================

    def remove_text(self, file_path, text_to_remove):

        path = Path(file_path)

        if not path.exists() or not path.is_file():
            return False, "Document not found."

        if not text_to_remove or not text_to_remove.strip():
            return False, "Please provide the text to remove."

        try:

            content = self._read_content(path)

            if text_to_remove not in content:
                return False, "The requested text was not found."

            updated_content = content.replace(
                text_to_remove,
                ""
            )

            output_path = self._save_content(
                path,
                updated_content
            )

            return True, (
                f"Text removed successfully. "
                f"Saved to: {output_path}"
            )

        except Exception as error:
            return False, f"Remove failed: {error}"
