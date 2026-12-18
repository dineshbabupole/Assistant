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
                "OPENROUTER_API_KEY is missing. "
                "Add it to your .env file."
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
                answer = "I couldn't generate a response."

            self.messages.append({
                "role": "assistant",
                "content": answer
            })

            # Keep the system prompt and the latest conversation turns.
            self.messages = [
                self.messages[0]
            ] + self.messages[-12:]

            return answer

        except Exception as error:

            # Remove the unanswered user message from conversation history.
            if self.messages and self.messages[-1]["role"] == "user":
                self.messages.pop()

            print(f"\nAI error: {error}")

            return (
                "I am having trouble connecting to my AI service. "
                "Please check your internet connection and API key."
            )