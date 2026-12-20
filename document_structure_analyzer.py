
from pathlib import Path
import json
from docx.text.run import Run
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from docx.text.paragraph import Paragraph
from docx.table import Table


class DocumentStructureAnalyzer:

    # ==========================================
    # BASIC HELPERS
    # ==========================================

    def _points(self, value):

        if value is None:
            return None

        try:
            return round(value.pt, 2)
        except (AttributeError, TypeError):
            return value

    def _color(self, color):

        try:
            if color and color.rgb:
                return str(color.rgb)
        except Exception:
            pass

        return None

    def _alignment(self, alignment):

        mapping = {
            WD_ALIGN_PARAGRAPH.LEFT: "left",
            WD_ALIGN_PARAGRAPH.CENTER: "center",
            WD_ALIGN_PARAGRAPH.RIGHT: "right",
            WD_ALIGN_PARAGRAPH.JUSTIFY: "justify"
        }

        return mapping.get(
            alignment,
            str(alignment) if alignment is not None else None
        )

    # ==========================================
    # FONT INFORMATION
    # ==========================================

    def _extract_font(self, font):

        return {
            "name": font.name,
            "size_pt": self._points(font.size),
            "bold": font.bold,
            "italic": font.italic,
            "underline": font.underline,
            "color": self._color(font.color),
            "all_caps": font.all_caps,
            "small_caps": font.small_caps
        }

    # ==========================================
    # PARAGRAPH FORMATTING
    # ==========================================

    def _extract_paragraph_format(self, paragraph):

        fmt = paragraph.paragraph_format

        line_spacing = fmt.line_spacing

        if line_spacing is not None:
            try:
                line_spacing = round(line_spacing.pt, 2)
            except AttributeError:
                pass

        return {
            "alignment": self._alignment(fmt.alignment),
            "space_before_pt": self._points(fmt.space_before),
            "space_after_pt": self._points(fmt.space_after),
            "line_spacing": line_spacing,
            "left_indent_pt": self._points(fmt.left_indent),
            "right_indent_pt": self._points(fmt.right_indent),
            "first_line_indent_pt": self._points(
                fmt.first_line_indent
            ),
            "keep_with_next": fmt.keep_with_next,
            "keep_together": fmt.keep_together,
            "page_break_before": fmt.page_break_before
        }

    # ==========================================
    # RUN INFORMATION
    # ==========================================

    
    def _extract_runs(self, paragraph):

        results = []

        for child in paragraph._p.iterchildren():

            # Normal text runs
            if child.tag == qn("w:r"):

                run = Run(child, paragraph)

                if not run.text and not run._r.xpath(".//w:drawing"):
                    continue

                results.append({
                    "text": run.text[:500],
                    "font": self._extract_font(run.font),
                    "style_name": (
                        run.style.name if run.style else None
                    ),
                    "is_hyperlink_text": False,
                    "url": None
                })

            # Hyperlink runs
            elif child.tag == qn("w:hyperlink"):

                relationship_id = child.get(qn("r:id"))

                url = None

                if relationship_id:
                    relationship = paragraph.part.rels.get(
                        relationship_id
                    )

                    if relationship:
                        url = relationship.target_ref

                for run_element in child.findall(qn("w:r")):

                    run = Run(run_element, paragraph)

                    results.append({
                        "text": run.text[:500],
                        "font": self._extract_font(run.font),
                        "style_name": (
                            run.style.name if run.style else None
                        ),
                        "is_hyperlink_text": True,
                        "url": url
                    })

        return results


    # ==========================================
    # NUMBERING INFORMATION
    # ==========================================

    def _extract_numbering(self, paragraph):

        p_pr = paragraph._p.pPr

        if p_pr is None:
            return None

        num_pr = p_pr.find(qn("w:numPr"))

        if num_pr is None:
            return None

        num_id = num_pr.find(qn("w:numId"))
        level = num_pr.find(qn("w:ilvl"))

        return {
            "num_id": (
                num_id.get(qn("w:val"))
                if num_id is not None else None
            ),
            "level": (
                level.get(qn("w:val"))
                if level is not None else None
            )
        }

    # ==========================================
    # IMAGE INFORMATION
    # ==========================================

    def _extract_images(self, paragraph, document):

        images = []

        for blip in paragraph._p.xpath(".//a:blip"):

            relationship_id = blip.get(
                qn("r:embed")
            )

            if not relationship_id:
                continue

            relationship = document.part.rels.get(
                relationship_id
            )

            if relationship is None:
                continue

            image_part = relationship.target_part

            images.append({
                "relationship_id": relationship_id,
                "filename": Path(
                    str(image_part.partname)
                ).name,
                "content_type": image_part.content_type
            })

        return images

    # ==========================================
    # PARAGRAPH CLASSIFICATION
    # ==========================================

    
    
    
    def _classify_paragraph(self, paragraph, numbering):

        text = paragraph.text.strip()

        if not text:
            return "empty"

        style_name = (
            paragraph.style.name
            if paragraph.style else ""
        )

        normalized_style = style_name.lower()

        # 1. Explicit Word styles
        if normalized_style == "title":
            return "title"

        if normalized_style.startswith("heading"):
            return "heading"

        # 2. Numbered or bulleted paragraphs
        if numbering is not None:
            return "list_item"

        visible_runs = [
            run for run in paragraph.runs
            if run.text.strip()
        ]

        if not visible_runs:
            return "body"

        all_bold = all(
            run.bold is True for run in visible_runs
        )

        # 3. Main headings
        if (
            len(text) <= 100
            and text.isupper()
            and all_bold
        ):
            return "possible_heading"

        # 4. Label followed by normal content
        if len(visible_runs) >= 2:

            first_run = visible_runs[0]

            remaining_runs = visible_runs[1:]

            if (
                first_run.bold is True
                and any(
                    run.bold is not True
                    for run in remaining_runs
                )
                and len(first_run.text.strip()) >= 3
            ):
                return "labelled_entry"

        # 5. Short bold subsection/project titles
        if len(text) <= 100 and all_bold:
            return "subheading"

        return "body"




    # ==========================================
    # PARAGRAPH EXTRACTION
    # ==========================================

    def _extract_paragraph(self, paragraph, document):

        numbering = self._extract_numbering(paragraph)

        images = self._extract_images(
            paragraph,
            document
        )

        return {
            "type": self._classify_paragraph(
                paragraph,
                numbering
            ),
            "text": paragraph.text,
            "style_name": (
                paragraph.style.name
                if paragraph.style else None
            ),
            "paragraph_format": (
                self._extract_paragraph_format(paragraph)
            ),
            "numbering": numbering,
            "runs": self._extract_runs(paragraph),
            "images": images,
            "contains_image": bool(images)
        }

    # ==========================================
    # TABLE EXTRACTION
    # ==========================================

    def _extract_table(self, table, table_index):

        rows = []

        for row_index, row in enumerate(table.rows):

            cells = []

            for cell_index, cell in enumerate(row.cells):

                paragraphs = []

                for paragraph in cell.paragraphs:

                    paragraphs.append({
                        "text": paragraph.text,
                        "style_name": (
                            paragraph.style.name
                            if paragraph.style else None
                        ),
                        "paragraph_format": (
                            self._extract_paragraph_format(
                                paragraph
                            )
                        ),
                        "runs": self._extract_runs(paragraph)
                    })

                cells.append({
                    "cell_index": cell_index,
                    "text": cell.text,
                    "paragraphs": paragraphs,
                    "width_inches": (
                        round(cell.width.inches, 2)
                        if cell.width else None
                    ),
                    "vertical_alignment": (
                        str(cell.vertical_alignment)
                        if cell.vertical_alignment is not None
                        else None
                    )
                })

            rows.append({
                "row_index": row_index,
                "cells": cells
            })

        return {
            "table_index": table_index,
            "rows_count": len(table.rows),
            "columns_count": len(table.columns),
            "style_name": (
                table.style.name if table.style else None
            ),
            "autofit": table.autofit,
            "rows": rows
        }

    # ==========================================
    # SECTION INFORMATION
    # ==========================================

    def _extract_sections(self, document):

        sections = []

        for index, section in enumerate(document.sections):

            sections.append({
                "section_index": index,
                "page_width_inches": round(
                    section.page_width.inches, 2
                ),
                "page_height_inches": round(
                    section.page_height.inches, 2
                ),
                "orientation": str(section.orientation),
                "top_margin_inches": round(
                    section.top_margin.inches, 2
                ),
                "bottom_margin_inches": round(
                    section.bottom_margin.inches, 2
                ),
                "left_margin_inches": round(
                    section.left_margin.inches, 2
                ),
                "right_margin_inches": round(
                    section.right_margin.inches, 2
                ),
                "header_distance_inches": round(
                    section.header_distance.inches, 2
                ),
                "footer_distance_inches": round(
                    section.footer_distance.inches, 2
                )
            })

        return sections

    # ==========================================
    # HEADER AND FOOTER INFORMATION
    # ==========================================

    def _extract_headers_footers(self, document):

        results = []

        for index, section in enumerate(document.sections):

            results.append({
                "section_index": index,
                "different_first_page_header_footer":
                    section.different_first_page_header_footer,
                "header": [
                    self._extract_paragraph(p, document)
                    for p in section.header.paragraphs
                ],
                "footer": [
                    self._extract_paragraph(p, document)
                    for p in section.footer.paragraphs
                ]
            })

        return results

    # ==========================================
    # DOCUMENT BODY ORDER
    # ==========================================

    def _extract_body_order(self, document):

        body_items = []
        paragraph_index = 0
        table_index = 0

        body = document.element.body

        for child in body.iterchildren():

            if isinstance(child, CT_P):

                paragraph = Paragraph(
                    child,
                    document
                )

                body_items.append({
                    "order": len(body_items),
                    "element_type": "paragraph",
                    "paragraph_index": paragraph_index,
                    "content": self._extract_paragraph(
                        paragraph,
                        document
                    )
                })

                paragraph_index += 1

            elif isinstance(child, CT_Tbl):

                table = Table(
                    child,
                    document
                )

                body_items.append({
                    "order": len(body_items),
                    "element_type": "table",
                    "table_index": table_index,
                    "content": self._extract_table(
                        table,
                        table_index
                    )
                })

                table_index += 1

        return body_items

    # ==========================================
    # MAIN ANALYSIS
    # ==========================================

    def analyze_document(self, file_path):

        path = Path(file_path)

        if not path.exists():
            return None, "Target document not found."

        if path.suffix.lower() != ".docx":
            return None, "Only DOCX files are supported."

        try:

            document = Document(path)

            body_order = self._extract_body_order(
                document
            )

            paragraphs = [
                item["content"]
                for item in body_order
                if item["element_type"] == "paragraph"
            ]

            tables = [
                item["content"]
                for item in body_order
                if item["element_type"] == "table"
            ]

            image_count = sum(
                len(paragraph["images"])
                for paragraph in paragraphs
            )

            type_counts = {}

            for paragraph in paragraphs:

                paragraph_type = paragraph["type"]

                type_counts[paragraph_type] = (
                    type_counts.get(paragraph_type, 0) + 1
                )

            profile = {
                "document_name": path.name,
                "document_path": str(path.resolve()),

                "structure": {
                    "body_element_count": len(body_order),
                    "paragraph_count": len(paragraphs),
                    "table_count": len(tables),
                    "image_count": image_count,
                    "section_count": len(document.sections),
                    "paragraph_type_counts": type_counts
                },

                "sections": self._extract_sections(
                    document
                ),

                "body_order": body_order,

                "headers_footers": (
                    self._extract_headers_footers(document)
                )
            }

            return profile, (
                "Document structure analysis completed successfully."
            )

        except Exception as error:

            return None, (
                f"Document structure analysis failed: {error}"
            )
