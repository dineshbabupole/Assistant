
from openai import OpenAI

from config import (
    OPENROUTER_API_KEY,
    OPENROUTER_BASE_URL,
    AI_MODEL,
    SYSTEM_PROMPT
)


class JarvisAI:

    def __init__(self):

        if not OPENROUTER_API_KEY:
            raise ValueError(
                "OPENROUTER_API_KEY is missing from .env"
            )

        self.client = OpenAI(
            api_key=OPENROUTER_API_KEY,
            base_url=OPENROUTER_BASE_URL,
            timeout=60.0
        )

        self.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        self.last_answer = None

    def ask(self, question):

        self.messages.append({
            "role": "user",
            "content": question
        })

        try:

            response = self.client.chat.completions.create(
                model=AI_MODEL,
                messages=self.messages
            )

            answer = response.choices[0].message.content

            if not answer:
                answer = "I could not generate a response."

            self.messages.append({
                "role": "assistant",
                "content": answer
            })

            self.last_answer = answer

            # Keep the system message and the latest 10 messages.
            self.messages = [
                self.messages[0]
            ] + self.messages[-10:]

            return answer

        except Exception as error:

            print(f"\nOpenRouter error: {error}")

            # Remove the failed user message.
            if self.messages[-1]["role"] == "user":
                self.messages.pop()

            return (
                "I am unable to connect to my AI service "
                "right now. Please try again."
            )

    def clear_memory(self):

        self.messages = [self.messages[0]]
        self.last_answer = None

    def repeat_answer(self):

        if self.last_answer:
            return self.last_answer

        return "I don't have a previous answer to repeat."
