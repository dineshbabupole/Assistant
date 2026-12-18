
class IntentRouter:

    def detect(self, text):

        text = text.lower().strip()
        words = text.split()

        # Clear conversation history
        clear_phrases = [
            "clear conversation",
            "clear our conversation",
            "forget this conversation",
            "clear chat",
            "reset conversation"
        ]

        if any(phrase in text for phrase in clear_phrases):
            return "clear"

        # Repeat the last response
        repeat_phrases = [
            "repeat that",
            "say that again",
            "repeat your answer",
            "repeat it"
        ]

        if any(phrase in text for phrase in repeat_phrases):
            return "repeat"

        # Help
        help_phrases = [
            "what can you do",
            "help me",
            "show your commands",
            "what are your commands"
        ]

        if any(phrase in text for phrase in help_phrases):
            return "help"

        # Shutdown
        exit_phrases = [
            "shut down",
            "shutdown",
            "turn yourself off",
            "stop jarvis",
            "exit jarvis",
            "goodbye jarvis"
        ]

        if text in exit_phrases:
            return "exit"

        # Normal conversation
        return "chat"
