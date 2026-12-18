
from intent_router import IntentRouter


class JarvisBrain:

    def __init__(self, jarvis_ai, jarvis_voice):

        self.ai = jarvis_ai
        self.voice = jarvis_voice
        self.router = IntentRouter()

    def handle(self, question):

        intent = self.router.detect(question)

        print(f"\nDetected intent: {intent}")

        if intent == "clear":

            self.ai.clear_memory()

            self.voice.speak(
                "Conversation history cleared."
            )

            return True

        elif intent == "repeat":

            answer = self.ai.repeat_answer()
            self.voice.speak(answer)

            return True

        elif intent == "help":

            help_text = (
                "I can answer questions, explain programming "
                "concepts, remember our recent conversation, "
                "repeat my previous answer, clear conversation "
                "history, and shut down when requested."
            )

            self.voice.speak(help_text)

            return True

        elif intent == "exit":

            self.voice.speak(
                "Shutting down. Goodbye."
            )

            return False

        elif intent == "chat":

            answer = self.ai.ask(question)
            self.voice.speak(answer)

            return True

        return True
