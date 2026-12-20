
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import ImageGrab
import os


load_dotenv()


class JarvisVision:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY not found in .env"
            )

        self.client = genai.Client(api_key=api_key)

        self.model = "gemini-3.5-flash-lite"

    # ======================================
    # CAPTURE SCREEN
    # ======================================

    def capture_screen(self):

        try:

            screenshot = ImageGrab.grab(all_screens=True)

            screenshot.thumbnail((1600, 1600))

            return screenshot

        except Exception as error:

            raise RuntimeError(
                f"Screenshot capture failed: {error}"
            )

    # ======================================
    # ANALYZE SCREEN
    # ======================================

    def analyze_screen(self, question):

        try:

            screenshot = self.capture_screen()

            response = self.client.models.generate_content(
                model=self.model,

                contents=[
                    question,
                    screenshot
                ],

                config=types.GenerateContentConfig(
                    system_instruction=(
                        "You are Jarvis, a desktop screen "
                        "analysis assistant. "
                        "Describe only what is visible. "
                        "Be accurate and clear. "
                        "If you cannot read something, say so. "
                        "Never pretend to see unclear details."
                    ),
                    max_output_tokens=700,
                    temperature=0.3
                )
            )

            answer = response.text

            if not answer:
                return "Gemini returned an empty response."

            return answer

        except Exception as error:

            print("\nGemini Vision Error:", error)

            return (
                "I couldn't analyze the screen. "
                f"Error: {error}"
            )

    # ======================================
    # CODE ERROR ANALYSIS
    # ======================================

    def suggest_code_fix(self):

        question = """
You are Jarvis, an experienced Python and Java
programming assistant.

Carefully inspect the screenshot.

If a programming error is visible:

1. Identify the programming language.
2. Identify the error message.
3. Explain the root cause in simple English.
4. Show corrected code if enough context is visible.
5. Explain exactly what needs to change.
6. Give a small example if useful.

If the screenshot does not contain a clear error,
say that you cannot identify a programming error.

IMPORTANT:
- Never invent missing code.
- Never claim that you tested the solution.
- Do not execute commands.
- Do not modify any files.
- Ask the user to share the source code if the
  screenshot does not show enough context.
"""

        return self.analyze_screen(question)
