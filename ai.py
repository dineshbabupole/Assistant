
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import SYSTEM_PROMPT

load_dotenv()


class JarvisAI:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing from .env"
            )

        self.client = genai.Client(api_key=api_key)

        self.model = "gemini-3.5-flash-lite"

        self.messages = []
        self.last_answer = None

    def ask(self, question):

        self.messages.append({
            "role": "user",
            "content": question
        })

        try:

            contents = []

            for message in self.messages:

                role = (
                    "model"
                    if message["role"] == "assistant"
                    else "user"
                )

                contents.append({
                    "role": role,
                    "parts": [
                        {"text": message["content"]}
                    ]
                })

            response = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.7,
                    max_output_tokens=1500
                )
            )

            answer = response.text

            if not answer:
                raise ValueError(
                    "Gemini returned an empty response."
                )

            self.messages.append({
                "role": "assistant",
                "content": answer
            })

            self.last_answer = answer

            self.messages = self.messages[-10:]

            return answer

        except Exception as error:

            print("\nGemini API Error:", error)

            if (
                self.messages
                and self.messages[-1]["role"] == "user"
            ):
                self.messages.pop()

            return (
                "I am unable to connect to Gemini right now. "
                "Please try again."
            )

    def clear_memory(self):

        self.messages = []
        self.last_answer = None

    def repeat_answer(self):

        if self.last_answer:
            return self.last_answer

        return "I don't have a previous answer to repeat."
