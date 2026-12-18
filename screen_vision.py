
import os
import base64
from io import BytesIO

from dotenv import load_dotenv
from openai import OpenAI
from PIL import ImageGrab

load_dotenv()


class JarvisVision:

    def __init__(self):

        api_key = os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            raise ValueError(
                "OPENROUTER_API_KEY not found in .env"
            )

        self.client = OpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1"
        )

        # A vision-capable model, separate from your chat model.
        self.model = "google/gemini-3-flash-preview"

    def capture_screen(self):

        try:
            screenshot = ImageGrab.grab(all_screens=True)

            # Reduce image size to control upload size and cost.
            screenshot.thumbnail((1600, 1600))

            buffer = BytesIO()

            screenshot.save(
                buffer,
                format="JPEG",
                quality=80
            )

            image_bytes = buffer.getvalue()

            image_base64 = base64.b64encode(
                image_bytes
            ).decode("utf-8")

            return (
                "data:image/jpeg;base64,"
                + image_base64
            )

        except Exception as error:
            raise RuntimeError(
                f"Screenshot capture failed: {error}"
            )

    def analyze_screen(self, question):

        try:

            image_url = self.capture_screen()

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are Jarvis, a desktop screen "
                            "analysis assistant. Describe only "
                            "what is visible. Be accurate and "
                            "clear. If you cannot read something, "
                            "say so. Never pretend to see details "
                            "that are unclear."
                        )
                    },
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": question
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": image_url
                                }
                            }
                        ]
                    }
                ],
                max_tokens=700
            )

            return response.choices[0].message.content

        except Exception as error:
    
          return f"I couldn't analyze the screen. Error: {error}"
    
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
        4. Show the corrected code if enough context is visible.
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
