
from pathlib import Path

import pymupdf
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table


class DocumentReader:

    SUPPORTED_EXTENSIONS = {
        ".pdf", ".docx", ".txt",
        ".py", ".java", ".js", ".html",
        ".css", ".json", ".xml", ".sql",
        ".md", ".c", ".cpp"
    }

    def read_pdf(self, file_path):
        try:
            pages = []
            empty_pages = []

            with pymupdf.open(file_path) as document:
                page_count = len(document)

                for number, page in enumerate(document, start=1):
                    page_text = page.get_text("text").strip()

                    if not page_text:
                        empty_pages.append(number)

                    pages.append(
                        f"\n--- PAGE {number} ---\n{page_text}"
                    )

            full_text = "\n".join(pages)

            if not full_text.strip():
                return None, (
                    "No selectable text found. "
                    "This PDF may require OCR."
                )

            message = f"Successfully extracted {page_count} pages."

            if empty_pages:
                message += (
                    f" Pages with no selectable text: {empty_pages}"
                )

            return full_text, message

        except Exception as error:
            return None, f"PDF extraction failed: {error}"

    def read_docx(self, file_path):
        try:
            document = Document(file_path)
            content = []

            # Preserve paragraph and table order.
            for element in document.element.body.iterchildren():

                if element.tag.endswith("}p"):
                    paragraph = Paragraph(element, document)
                    text = paragraph.text.strip()

                    if text:
                        content.append(text)

                elif element.tag.endswith("}tbl"):
                    table = Table(element, document)

                    for row in table.rows:
                        cells = [
                            cell.text.strip()
                            for cell in row.cells
                        ]
                        content.append(" | ".join(cells))

            full_text = "\n".join(content)

            if not full_text.strip():
                return None, "No text found in this DOCX file."

            return full_text, "Successfully extracted DOCX content."

        except Exception as error:
            return None, f"DOCX extraction failed: {error}"

    def read_text(self, file_path):
        encodings = ["utf-8-sig", "utf-16", "cp1252"]

        for encoding in encodings:
            try:
                with open(
                    file_path,
                    "r",
                    encoding=encoding
                ) as file:
                    content = file.read()

                if not content.strip():
                    return None, "The file is empty."

                return content, (
                    f"Successfully extracted text using {encoding}."
                )

            except UnicodeError:
                continue

        try:
            with open(
                file_path,
                "r",
                encoding="utf-8",
                errors="replace"
            ) as file:
                content = file.read()

            if not content.strip():
                return None, "The file is empty."

            return content, "Extracted text with some encoding replacements."

        except Exception as error:
            return None, f"Text extraction failed: {error}"

    def read_document(self, file_path):
        path = Path(file_path)

        if not path.exists() or not path.is_file():
            return None, "Document not found."

        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            return None, f"Unsupported file type: {extension}"

        if extension == ".pdf":
            return self.read_pdf(path)

        if extension == ".docx":
            return self.read_docx(path)

        return self.read_text(path)
