
from pathlib import Path
from docx import Document


class DocumentIntegrityChecker:

    def _get_paragraph_text(self, document):

        return [
            paragraph.text
            for paragraph in document.paragraphs
        ]

    def _get_table_data(self, document):

        tables = []

        for table in document.tables:

            rows = []

            for row in table.rows:

                rows.append([
                    cell.text
                    for cell in row.cells
                ])

            tables.append(rows)

        return tables

    def _get_hyperlinks(self, document):

        hyperlinks = []

        for paragraph in document.paragraphs:

            for hyperlink in paragraph._p.xpath(
                ".//w:hyperlink"
            ):

                relationship_id = hyperlink.get(
                    "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
                )

                if not relationship_id:
                    continue

                relationship = paragraph.part.rels.get(
                    relationship_id
                )

                if relationship:
                    hyperlinks.append(
                        relationship.target_ref
                    )

        return hyperlinks

    def _get_image_count(self, document):

        return len(
            document.part.package.image_parts
        )

    def _get_section_data(self, document):

        sections = []

        for section in document.sections:

            sections.append({
                "width": round(
                    section.page_width.inches, 3
                ),
                "height": round(
                    section.page_height.inches, 3
                ),
                "top_margin": round(
                    section.top_margin.inches, 3
                ),
                "bottom_margin": round(
                    section.bottom_margin.inches, 3
                ),
                "left_margin": round(
                    section.left_margin.inches, 3
                ),
                "right_margin": round(
                    section.right_margin.inches, 3
                )
            })

        return sections

    def _get_header_footer_text(self, document):

        results = []

        for section in document.sections:

            results.append({
                "header": [
                    p.text for p in section.header.paragraphs
                ],
                "footer": [
                    p.text for p in section.footer.paragraphs
                ]
            })

        return results

    def compare_documents(
        self,
        original_path,
        formatted_path
    ):

        original_path = Path(original_path)
        formatted_path = Path(formatted_path)

        if not original_path.exists():
            raise FileNotFoundError(original_path)

        if not formatted_path.exists():
            raise FileNotFoundError(formatted_path)

        original = Document(str(original_path))
        formatted = Document(str(formatted_path))

        checks = {
            "paragraphs": (
                self._get_paragraph_text(original)
                == self._get_paragraph_text(formatted)
            ),

            "tables": (
                self._get_table_data(original)
                == self._get_table_data(formatted)
            ),

            "hyperlinks": (
                self._get_hyperlinks(original)
                == self._get_hyperlinks(formatted)
            ),

            "images": (
                self._get_image_count(original)
                == self._get_image_count(formatted)
            ),

            "sections": (
                self._get_section_data(original)
                == self._get_section_data(formatted)
            ),

            "headers_footers": (
                self._get_header_footer_text(original)
                == self._get_header_footer_text(formatted)
            )
        }

        return {
            "success": all(checks.values()),
            "checks": checks,
            "message": (
                "Document integrity verified."
                if all(checks.values())
                else "Document integrity differences detected."
            )
        }
