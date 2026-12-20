
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image


load_dotenv()


class FormattingVision:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY not found in .env"
            )

        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-3.5-flash-lite"

    # ==========================================
    # IMAGE LOADING
    # ==========================================

    def _load_image(self, image_path):

        path = Path(image_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Image not found: {path}"
            )

        allowed_extensions = {
            ".png", ".jpg", ".jpeg", ".webp", ".bmp"
        }

        if path.suffix.lower() not in allowed_extensions:
            raise ValueError(
                "Unsupported image format. "
                "Use PNG, JPG, JPEG, WEBP or BMP."
            )

        with Image.open(path) as source:

            image = source.convert("RGB")

            # Keep the image within a reasonable size.
            image.thumbnail((2000, 2000))

            return image.copy()

    # ==========================================
    # GEMINI RESPONSE PARSING
    # ==========================================

    def _parse_json(self, response_text):

        if not response_text:
            raise ValueError(
                "Gemini returned an empty response."
            )

        cleaned = response_text.strip()

        # Remove Markdown JSON fences if present.
        cleaned = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned,
            flags=re.IGNORECASE
        )

        cleaned = re.sub(
            r"\s*```$",
            "",
            cleaned
        )

        try:
            return json.loads(cleaned)

        except json.JSONDecodeError:

            # Try extracting the outermost JSON object.
            start = cleaned.find("{")
            end = cleaned.rfind("}")

            if start == -1 or end == -1:
                raise ValueError(
                    "Gemini did not return valid JSON."
                )

            return json.loads(cleaned[start:end + 1])

    # ==========================================
    # PROFILE VALIDATION
    # ==========================================

    def _validate_profile(self, profile):

        if not isinstance(profile, dict):
            raise ValueError(
                "Formatting profile must be a JSON object."
            )

        required_sections = [
            "page",
            "default_text",
            "title",
            "headings",
            "body",
            "lists",
            "tables",
            "colors",
            "uncertain_fields"
        ]

        for section in required_sections:

            if section not in profile:
                profile[section] = None

        profile["source_type"] = "image"

        return profile

    # ==========================================
    # IMAGE FORMATTING ANALYSIS
    # ==========================================

    def analyze_formatting_image(self, image_path):

        try:

            image = self._load_image(image_path)

            prompt = """
You are a professional document-formatting analyst.

Analyze the provided image. It may be:
1. A screenshot of a Word document.
2. A photograph or scan of a printed document.
3. A formatting specification sheet.
4. A screenshot showing document formatting requirements.

Your task is to identify the formatting rules that are
actually visible in the image.

IMPORTANT RULES:

- Do not invent font names, font sizes, margins or spacing.
- If a value cannot be determined reliably, use null.
- Distinguish visible observations from assumptions.
- If the image contains explicit formatting instructions,
  prioritize those instructions.
- If the image shows a formatted document, describe the
  visible formatting rather than pretending to know hidden
  Word settings.
- Return valid JSON only. Do not use Markdown fences.
- Use numbers for numeric values.
- Use null for unknown values.
- Do not include comments outside the JSON.

Return this JSON structure:

{
  "page": {
    "paper_size": null,
    "orientation": null,
    "margins": {
      "top_inches": null,
      "bottom_inches": null,
      "left_inches": null,
      "right_inches": null
    },
    "background_color": null
  },

  "default_text": {
    "font_name": null,
    "font_size_pt": null,
    "font_color": null,
    "alignment": null,
    "line_spacing": null,
    "space_before_pt": null,
    "space_after_pt": null
  },

  "title": {
    "font_name": null,
    "font_size_pt": null,
    "bold": null,
    "italic": null,
    "underline": null,
    "color": null,
    "alignment": null,
    "capitalization": null,
    "space_before_pt": null,
    "space_after_pt": null
  },

  "headings": [
    {
      "level_or_type": null,
      "font_name": null,
      "font_size_pt": null,
      "bold": null,
      "italic": null,
      "underline": null,
      "color": null,
      "alignment": null,
      "space_before_pt": null,
      "space_after_pt": null
    }
  ],

  "body": {
    "font_name": null,
    "font_size_pt": null,
    "font_color": null,
    "alignment": null,
    "line_spacing": null,
    "paragraph_spacing": null,
    "indentation": null
  },

  "lists": {
    "bullet_style": null,
    "numbering_style": null,
    "indentation": null,
    "spacing": null
  },

  "tables": {
    "present": null,
    "header_background_color": null,
    "header_text_color": null,
    "header_bold": null,
    "border_style": null,
    "alignment": null
  },

  "colors": {
    "primary": null,
    "secondary": null,
    "body_text": null,
    "background": null
  },

  "additional_instructions": [],

  "uncertain_fields": [],

  "visual_observations": []
}

For measurements:
- Use inches for page margins only when they are explicitly
  shown or can be reliably measured from a visible ruler.
- Use points for font sizes only when explicitly stated or
  reliably identifiable.
- Do not estimate exact measurements from an ordinary
  screenshot.
- For alignment, use only: left, center, right, justify.
- For line spacing, use a number only if it is clear.
- Use descriptive text for bullet_style and border_style.
- In uncertain_fields, list important settings that cannot
  be determined from this image.
- In visual_observations, describe visible features such as
  title placement, color usage, spacing, borders and layout.

Analyze the image carefully and return the JSON.
"""

            response = self.client.models.generate_content(
                model=self.model,
                contents=[
                    prompt,
                    image
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2,
                    max_output_tokens=3000
                )
            )

            profile = self._parse_json(response.text)

            profile = self._validate_profile(profile)

            profile["source_image"] = Path(
                image_path
            ).name

            return profile, (
                "Image formatting analysis completed successfully."
            )

        except Exception as error:

            return None, (
                f"Formatting image analysis failed: {error}"
            )
