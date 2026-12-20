
import json
import re
from pathlib import Path
import os
import tempfile

from document_integrity_checker import DocumentIntegrityChecker
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from document_structure_analyzer import DocumentStructureAnalyzer

class DocumentFormatter:

    def __init__(self, profile_path="image_formatting.json"):

        self.profile_path = Path(profile_path)
        self.structure_analyzer = DocumentStructureAnalyzer()
        self.integrity_checker = DocumentIntegrityChecker()
        if not self.profile_path.exists():
            raise FileNotFoundError(
                f"Formatting profile not found: {self.profile_path}"
            )

        with open(self.profile_path, "r", encoding="utf-8") as file:
            self.profile = json.load(file)

    # ==========================================
    # COLOR HELPER
    # ==========================================

    def _get_color(self, value):

        if not isinstance(value, str):
            return None

        value = value.strip()

        if not re.fullmatch(r"#?[0-9A-Fa-f]{6}", value):
            return None

        value = value.lstrip("#")

        return RGBColor(
            int(value[0:2], 16),
            int(value[2:4], 16),
            int(value[4:6], 16)
        )

    # ==========================================
    # FONT HELPER
    # ==========================================

    def _get_font_name(self, value):

        if not isinstance(value, str):
            return None

        value = value.strip()

        # Ignore uncertain font alternatives.
        if "/" in value or "," in value:
            return None

        return value if value else None

    # ==========================================
    # ALIGNMENT HELPER
    # ==========================================

    def _get_alignment(self, value):

        mapping = {
            "left": WD_ALIGN_PARAGRAPH.LEFT,
            "center": WD_ALIGN_PARAGRAPH.CENTER,
            "right": WD_ALIGN_PARAGRAPH.RIGHT,
            "justify": WD_ALIGN_PARAGRAPH.JUSTIFY
        }

        if not isinstance(value, str):
            return None

        return mapping.get(value.lower().strip())

    # ==========================================
    # PAGE FORMATTING
    # ==========================================

    def apply_page_formatting(self, document):

        # Preserve original page dimensions and margins.
        # Resume layout has priority over image defaults.

        print("Original page layout preserved.")

    # ==========================================
    # PARAGRAPH CLASSIFICATION
    # ==========================================

    
    def _classify_paragraph(self, paragraph):

        text = paragraph.text.strip()

        if not text:
            return "empty"

        # Check numbering before heading detection.
        pPr = paragraph._p.pPr

        if (
            pPr is not None
            and pPr.numPr is not None
        ):
            return "list_item"

        style_name = (
            paragraph.style.name.lower()
            if paragraph.style else ""
        )

        if style_name == "title":
            return "title"

        if style_name.startswith("heading"):
            return "heading"

        visible_runs = [
            run for run in paragraph.runs
            if run.text.strip()
        ]

        if not visible_runs:
            return "body"

        if (
            len(text) <= 100
            and all(run.bold is True for run in visible_runs)
        ):
            return "possible_heading"

        if len(visible_runs) >= 2:

            first_run = visible_runs[0]
            remaining_runs = visible_runs[1:]

            if (
                first_run.bold is True
                and any(run.bold is not True for run in remaining_runs)
                and len(first_run.text.strip()) >= 3
            ):
                return "labelled_entry"

        return "body"


    # ==========================================
    # APPLY RUN FORMATTING
    # ==========================================

    def _apply_run_formatting(self, paragraph, settings):

        if not settings:
            return

        font_name = self._get_font_name(
            settings.get("font_name")
        )

        font_size = settings.get("font_size_pt")

        color = self._get_color(
            settings.get("color")
        )

        bold = settings.get("bold")
        italic = settings.get("italic")
        underline = settings.get("underline")

        for run in paragraph.runs:

            if font_name:
                run.font.name = font_name

            # Do not increase font size automatically.
            # Original resume font sizes are preserved.

            if color:
                run.font.color.rgb = color

            if bold is not None:
                run.bold = bold

            if italic is not None:
                run.italic = italic

            if underline is not None:
                run.underline = underline

    # ==========================================
    # APPLY PARAGRAPH FORMATTING
    # ==========================================

    def _apply_paragraph_formatting(self, paragraph, settings):

        if not settings:
            return

        alignment = self._get_alignment(
            settings.get("alignment")
        )

        if alignment is not None:
            paragraph.alignment = alignment

        # Preserve existing line spacing and paragraph spacing.
        # The reference image's 1.5 spacing is not applied
        # because the target is a compact one-page resume.

    # ==========================================
    # FIND HEADING PROFILE
    # ==========================================

    def _get_heading_settings(self, paragraph_type):

        headings = self.profile.get("headings", [])

        for heading in headings:

            level = str(
                heading.get("level_or_type", "")
            ).lower()

            if paragraph_type == "heading":

                if level in ("heading 1", "heading1"):
                    return heading

            elif paragraph_type == "possible_heading":

                if level in ("heading 1", "heading1"):
                    return heading

        return None

    # ==========================================
    # APPLY TEXT FORMATTING
    # ==========================================

    
    def apply_text_formatting(self, document, structure):

        title_settings = self.profile.get("title", {})

        heading_settings = self.profile.get("headings", [])

        heading_one = next(
            (
                item for item in heading_settings
                if str(item.get("level_or_type", "")).lower()
                in ("heading 1", "heading1")
            ),
            {}
        )

        subheading_settings = next(
            (
                item for item in heading_settings
                if str(item.get("level_or_type", "")).lower()
                in ("subheading", "sub-heading")
            ),
            {}
        )

        for item in structure["body_order"]:

            if item["element_type"] != "paragraph":
                continue

            paragraph_index = item["paragraph_index"]

            if paragraph_index >= len(document.paragraphs):
                continue

            paragraph = document.paragraphs[paragraph_index]

            paragraph_type = item["content"]["type"]

            if paragraph_type == "title":

                self._apply_run_formatting(
                    paragraph,
                    title_settings
                )

                self._apply_paragraph_formatting(
                    paragraph,
                    title_settings
                )

            elif paragraph_type in (
                "heading",
                "possible_heading"
            ):

                self._apply_run_formatting(
                    paragraph,
                    heading_one
                )

                self._apply_paragraph_formatting(
                    paragraph,
                    heading_one
                )

            elif paragraph_type == "subheading":

                self._apply_run_formatting(
                    paragraph,
                    subheading_settings
                )

                self._apply_paragraph_formatting(
                    paragraph,
                    subheading_settings
                )

            elif paragraph_type in (
                "labelled_entry",
                "body",
                "list_item",
                "empty"
            ):

                # Preserve original formatting.
                continue


    # ==========================================
    # FORMAT DOCUMENT
    # ==========================================

    
    def format_document(self, input_path, output_path):

        # ==========================================
        # 1. VALIDATE PATHS
        # ==========================================

        input_path = Path(input_path)
        output_path = Path(output_path)

        if not input_path.exists():
            raise FileNotFoundError(
                f"Input document not found: {input_path}"
            )

        if not input_path.is_file():
            raise ValueError(
                "Input path must point to a file."
            )

        if input_path.suffix.lower() != ".docx":
            raise ValueError(
                "Input file must have .docx extension."
            )

        if output_path.suffix.lower() != ".docx":
            raise ValueError(
                "Output file must have .docx extension."
            )

        if input_path.resolve() == output_path.resolve():
            raise ValueError(
                "Output path must be different from original."
            )

        # ==========================================
        # 2. LOAD DOCUMENT
        # ==========================================

        document = Document(str(input_path))

        # ==========================================
        # 3. ANALYZE DOCUMENT STRUCTURE
        # ==========================================

        structure = self.analyze_target_structure(
            input_path
        )

        original_paragraph_count = len(document.paragraphs)

        # ==========================================
        # 4. APPLY FORMATTING
        # ==========================================

        self.apply_text_formatting(
            document,
            structure
        )

        # ==========================================
        # 5. CREATE OUTPUT DIRECTORY
        # ==========================================

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        
        # ==========================================
        # 6. SAVE TO TEMPORARY FILE
        # ==========================================

        file_descriptor, temp_path = tempfile.mkstemp(
            suffix=".docx",
            prefix="jarvis_validation_",
            dir=str(output_path.parent)
        )

        os.close(file_descriptor)

        try:

            document.save(temp_path)

            # ==========================================
            # 7. VERIFY DOCUMENT INTEGRITY
            # ==========================================

            integrity_result = (
                self.integrity_checker.compare_documents(
                    input_path,
                    temp_path
                )
            )

            if not integrity_result["success"]:

                raise RuntimeError(
                    "Document integrity verification failed: "
                    + str(integrity_result["checks"])
                )

            # ==========================================
            # 8. MOVE VERIFIED FILE TO FINAL LOCATION
            # ==========================================

            os.replace(
                temp_path,
                output_path
            )

        finally:

            if os.path.exists(temp_path):
                os.remove(temp_path)

        return {
            "success": True,
            "input": str(input_path),
            "output": str(output_path),
            "paragraphs_preserved": original_paragraph_count,
            "integrity_checks": integrity_result["checks"],
            "message": (
                "Formatting completed. "
                "All integrity checks passed."
            )
        }


    def analyze_target_structure(self, input_path):

        profile, message = self.structure_analyzer.analyze_document(
            input_path
        )

        if profile is None:
            raise ValueError(message)

        print("\n===== DOCUMENT STRUCTURE =====")

        print(
            json.dumps(
                profile["structure"],
                indent=4
            )
        )

        return profile