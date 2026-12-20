
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


class DocumentStyleAnalyzer:

    # ==========================================
    # BASIC HELPERS
    # ==========================================

    def _get_points(self, value):

        if value is None:
            return None

        try:
            return round(value.pt, 2)

        except (AttributeError, TypeError):
            return value

    def _get_color(self, color):

        try:
            if color and color.rgb:
                return str(color.rgb)

        except Exception:
            pass

        return None

    # ==========================================
    # FONT EXTRACTION
    # ==========================================

    def _extract_font(self, font):

        return {
            "name": font.name,
            "size_pt": self._get_points(font.size),
            "bold": font.bold,
            "italic": font.italic,
            "underline": font.underline,
            "color": self._get_color(font.color)
        }

    # ==========================================
    # PARAGRAPH FORMATTING
    # ==========================================

    def _extract_paragraph_format(self, paragraph_format):

        alignment_map = {
            WD_ALIGN_PARAGRAPH.LEFT: "left",
            WD_ALIGN_PARAGRAPH.CENTER: "center",
            WD_ALIGN_PARAGRAPH.RIGHT: "right",
            WD_ALIGN_PARAGRAPH.JUSTIFY: "justify"
        }

        alignment = paragraph_format.alignment

        line_spacing = paragraph_format.line_spacing

        if line_spacing is not None:
            try:
                line_spacing = round(
                    line_spacing.pt, 2
                )
            except AttributeError:
                pass

        return {
            "alignment": alignment_map.get(
                alignment,
                str(alignment) if alignment is not None else None
            ),
            "space_before_pt": self._get_points(
                paragraph_format.space_before
            ),
            "space_after_pt": self._get_points(
                paragraph_format.space_after
            ),
            "line_spacing": line_spacing,
            "left_indent_pt": self._get_points(
                paragraph_format.left_indent
            ),
            "right_indent_pt": self._get_points(
                paragraph_format.right_indent
            ),
            "first_line_indent_pt": self._get_points(
                paragraph_format.first_line_indent
            ),
            "keep_with_next": paragraph_format.keep_with_next,
            "keep_together": paragraph_format.keep_together,
            "page_break_before": paragraph_format.page_break_before
        }

    # ==========================================
    # RUN EXTRACTION
    # ==========================================

    def _extract_runs(self, paragraph):

        runs = []

        for run in paragraph.runs:

            if not run.text:
                continue

            run_data = {
                "text": run.text[:200],
                "font": self._extract_font(run.font)
            }

            runs.append(run_data)

        return runs

    # ==========================================
    # NUMBERING / BULLET INFORMATION
    # ==========================================

    def _extract_numbering(self, paragraph):

        p_pr = paragraph._p.pPr

        if p_pr is None:
            return None

        num_pr = p_pr.find(qn("w:numPr"))

        if num_pr is None:
            return None

        num_id_element = num_pr.find(qn("w:numId"))
        level_element = num_pr.find(qn("w:ilvl"))

        return {
            "num_id": (
                num_id_element.get(qn("w:val"))
                if num_id_element is not None else None
            ),
            "level": (
                level_element.get(qn("w:val"))
                if level_element is not None else None
            )
        }

    # ==========================================
    # PARAGRAPH EXTRACTION
    # ==========================================

    def _extract_paragraphs(self, paragraphs):

        results = []

        for index, paragraph in enumerate(paragraphs):

            text = paragraph.text.strip()

            if not text:
                continue

            results.append({
                "paragraph_index": index,
                "text_sample": text[:200],
                "style_name": (
                    paragraph.style.name
                    if paragraph.style else None
                ),
                "paragraph_format":
                    self._extract_paragraph_format(
                        paragraph.paragraph_format
                    ),
                "numbering": self._extract_numbering(
                    paragraph
                ),
                "runs": self._extract_runs(paragraph)
            })

        return results

    # ==========================================
    # TABLE EXTRACTION
    # ==========================================

    def _extract_tables(self, document):

        tables = []

        for table_index, table in enumerate(document.tables):

            rows = []

            for row_index, row in enumerate(table.rows):

                cells = []

                for cell_index, cell in enumerate(row.cells):

                    paragraphs = []

                    for paragraph in cell.paragraphs:

                        if paragraph.text.strip():

                            paragraphs.append({
                                "text": paragraph.text[:200],
                                "style_name": (
                                    paragraph.style.name
                                    if paragraph.style else None
                                ),
                                "paragraph_format":
                                    self._extract_paragraph_format(
                                        paragraph.paragraph_format
                                    ),
                                "runs": self._extract_runs(
                                    paragraph
                                )
                            })

                    cells.append({
                        "cell_index": cell_index,
                        "text": cell.text[:500],
                        "paragraphs": paragraphs,
                        "vertical_alignment": (
                            str(cell.vertical_alignment)
                            if cell.vertical_alignment is not None
                            else None
                        ),
                        "width_inches": (
                            round(cell.width.inches, 2)
                            if cell.width else None
                        )
                    })

                rows.append({
                    "row_index": row_index,
                    "cells": cells
                })

            tables.append({
                "table_index": table_index,
                "rows_count": len(table.rows),
                "columns_count": len(table.columns),
                "style": (
                    table.style.name
                    if table.style else None
                ),
                "autofit": table.autofit,
                "rows": rows
            })

        return tables

    # ==========================================
    # HEADER AND FOOTER EXTRACTION
    # ==========================================

    def _extract_header_footer(self, sections):

        results = []

        for section_index, section in enumerate(sections):

            header_paragraphs = self._extract_paragraphs(
                section.header.paragraphs
            )

            footer_paragraphs = self._extract_paragraphs(
                section.footer.paragraphs
            )

            results.append({
                "section_index": section_index,
                "different_first_page_header_footer":
                    section.different_first_page_header_footer,
                "header": header_paragraphs,
                "footer": footer_paragraphs
            })

        return results

    # ==========================================
    # PAGE / SECTION SETTINGS
    # ==========================================

    def _extract_sections(self, document):

        sections = []

        for section in document.sections:

            sections.append({

                "page_width_inches":
                    round(section.page_width.inches, 2),

                "page_height_inches":
                    round(section.page_height.inches, 2),

                "top_margin_inches":
                    round(section.top_margin.inches, 2),

                "bottom_margin_inches":
                    round(section.bottom_margin.inches, 2),

                "left_margin_inches":
                    round(section.left_margin.inches, 2),

                "right_margin_inches":
                    round(section.right_margin.inches, 2),

                "header_distance_inches":
                    round(section.header_distance.inches, 2),

                "footer_distance_inches":
                    round(section.footer_distance.inches, 2),

                "orientation": str(section.orientation),

                "start_type": str(section.start_type)
            })

        return sections

    # ==========================================
    # STYLE EXTRACTION
    # ==========================================

    def _extract_styles(self, document):

        styles = {}

        for style in document.styles:

            if style.type not in (
                WD_STYLE_TYPE.PARAGRAPH,
                WD_STYLE_TYPE.CHARACTER,
                WD_STYLE_TYPE.TABLE
            ):
                continue

            style_data = {
                "type": str(style.type),
                "base_style": (
                    style.base_style.name
                    if style.base_style else None
                )
            }

            if style.type in (
                WD_STYLE_TYPE.PARAGRAPH,
                WD_STYLE_TYPE.CHARACTER
            ):

                style_data["font"] = self._extract_font(
                    style.font
                )

            if style.type == WD_STYLE_TYPE.PARAGRAPH:

                style_data["paragraph"] = (
                    self._extract_paragraph_format(
                        style.paragraph_format
                    )
                )

            styles[style.name] = style_data

        return styles

    # ==========================================
    # MAIN EXTRACTION METHOD
    # ==========================================

    def extract_styles(self, file_path):

        path = Path(file_path)

        if not path.exists():
            return None, "Reference document not found."

        if path.suffix.lower() != ".docx":
            return None, "Reference must be a DOCX file."

        try:

            document = Document(path)

            styles = self._extract_styles(document)

            sections = self._extract_sections(document)

            paragraphs = self._extract_paragraphs(
                document.paragraphs
            )

            tables = self._extract_tables(document)

            headers_footers = self._extract_header_footer(
                document.sections
            )

            profile = {

                "reference_document": path.name,

                "styles": styles,

                "sections": sections,

                "paragraph_samples": paragraphs,

                "tables": tables,

                "headers_footers": headers_footers,

                "structure": {

                    "paragraph_count":
                        len(document.paragraphs),

                    "table_count":
                        len(document.tables),

                    "image_count":
                        len(document.inline_shapes),

                    "style_count":
                        len(styles),

                    "section_count":
                        len(document.sections),

                    "table_styles": [
                        table.style.name
                        if table.style else None
                        for table in document.tables
                    ]
                }
            }

            return profile, (
                "Reference document formatting extracted successfully."
            )

        except Exception as error:

            return None, (
                f"Style extraction failed: {error}"
            )
