
from intent_router import IntentRouter
from computer_control import ComputerControl
from screen_vision import JarvisVision
from code_assistant import CodeAssistant
from file_manager import FileManager
from file_manager import FileManager
class JarvisBrain:

    def __init__(self, jarvis_ai, jarvis_voice):

        self.ai = jarvis_ai
        self.voice = jarvis_voice

        self.router = IntentRouter()
        self.computer = ComputerControl()
        self.jarvis_vision = JarvisVision()
        self.code_assistant = CodeAssistant(self.ai)
        self.file_manager = FileManager()
        self.file_manager = FileManager()
    def handle(self, question):

        intent = self.router.detect(question)

        print(f"\nDetected intent: {intent}")

        # ==================================
        # CLEAR CONVERSATION
        # ==================================

        if intent == "clear":

            self.ai.clear_memory()

            self.voice.speak(
                "Conversation history cleared."
            )

            return True

        # ==================================
        # REPEAT ANSWER
        # ==================================

        elif intent == "repeat":

            answer = self.ai.repeat_answer()

            self.voice.speak(answer)

            return True

        # ==================================
        # HELP
        # ==================================

        elif intent == "help":

            help_text = (
                            "I can answer questions, open and close applications, "
                            "open websites, search Google, play YouTube videos, "
                            "increase and decrease volume, mute and unmute sound, "
                            "pause and resume media, skip to the next or previous track, "
                            "repeat answers, clear conversation history and shut down."
                        )

            self.voice.speak(help_text)

            return True

        # ==================================
        # SHUTDOWN
        # ==================================

        elif intent == "exit":

            self.voice.speak(
                "Shutting down. Goodbye."
            )

            return False

        # ==================================
        # YOUTUBE VIDEO PLAYBACK
        # ==================================

        elif intent == "youtube_play":

            query = question.lower().strip()

            prefixes = [
                "play video ",
                "play song ",
                "play music ",
                "play "
            ]

            for prefix in prefixes:

                if query.startswith(prefix):
                    query = query[len(prefix):].strip()
                    break

            # Remove optional trailing phrase
            if query.endswith(" on youtube"):
                query = query[:-11].strip()

            result = self.computer.play_youtube(query)

            print(result)

            self.voice.speak(result)

            return True

        # ==================================
        # GOOGLE SEARCH
        # ==================================

        elif intent == "google_search":

            query = question.lower().strip()

            prefixes = [
                "search google for ",
                "search for ",
                "google "
            ]

            for prefix in prefixes:

                if query.startswith(prefix):
                    query = query[len(prefix):].strip()
                    break

            result = self.computer.search_google(query)

            print(result)

            self.voice.speak(result)

            return True

        # ==================================
        # OPEN APPLICATION OR WEBSITE
        # ==================================
                # ==================================
        # OPEN FILE
        # ==================================

        elif intent == "open_file":

            filename = question.lower().strip()

            prefixes = [
                "open file ",
                "open the file ",
                "open my file "
            ]

            for prefix in prefixes:
                if filename.startswith(prefix):
                    filename = filename[len(prefix):].strip()
                    break

            result = self.file_manager.open_file(filename)

            print(result)
            self.voice.speak(result)

            return True
        elif intent == "open_app":

            app_name = question.lower().strip()

            for phrase in ["open ", "launch ", "start "]:

                if app_name.startswith(phrase):
                    app_name = app_name[len(phrase):].strip()
                    break

            result = self.computer.open_application(app_name)

            print(result)

            self.voice.speak(result)

            return True

        # ==================================
        # CLOSE APPLICATION
        # ==================================

        elif intent == "close_app":

            app_name = question.lower().strip()

            for phrase in ["close ", "exit "]:

                if app_name.startswith(phrase):
                    app_name = app_name[len(phrase):].strip()
                    break

            result = self.computer.close_application(app_name)

            print(result)

            self.voice.speak(result)

            return True

        # ==================================
        # NORMAL AI CONVERSATION
        # ==================================

        elif intent == "chat":

            answer = self.ai.ask(question)

            self.voice.speak(answer)

            return True
        
        # ==================================
        # VOLUME UP
        # ==================================

        elif intent == "volume_up":

            result = self.computer.volume_up()
            print(result)
            self.voice.speak(result)
            return True

        # ==================================
        # VOLUME DOWN
        # ==================================

        elif intent == "volume_down":

            result = self.computer.volume_down()
            print(result)
            self.voice.speak(result)
            return True

        # ==================================
        # MUTE
        # ==================================

        elif intent == "mute":

            result = self.computer.mute_volume()
            print(result)
            self.voice.speak(result)
            return True

        # ==================================
        # UNMUTE
        # ==================================

        elif intent == "unmute":

            result = self.computer.unmute_volume()
            print(result)
            self.voice.speak(result)
            return True

        # ==================================
        # MEDIA PAUSE
        # ==================================

        elif intent == "media_pause":

            result = self.computer.media_play_pause()
            print(result)
            self.voice.speak("Pause command sent.")
            return True

        # ==================================
        # MEDIA RESUME
        # ==================================

        elif intent == "media_resume":

            result = self.computer.media_play_pause()
            print(result)
            self.voice.speak("Resume command sent.")
            return True

        # ==================================
        # MEDIA TOGGLE
        # ==================================

        elif intent == "media_toggle":

            result = self.computer.media_play_pause()
            print(result)
            self.voice.speak(result)
            return True

        # ==================================
        # NEXT MEDIA
        # ==================================

        elif intent == "media_next":

            result = self.computer.media_next()
            print(result)
            self.voice.speak(result)
            return True

        # ==================================
        # PREVIOUS MEDIA
        # ==================================

        elif intent == "media_previous":

            result = self.computer.media_previous()
            print(result)
            self.voice.speak(result)
            return True
        
        # ==================================
        # MINIMIZE WINDOW
        # ==================================

        elif intent == "minimize_window":

            result = self.computer.minimize_window()
            print(result)
            self.voice.speak(result)
            return True

        # ==================================
        # MAXIMIZE WINDOW
        # ==================================

        elif intent == "maximize_window":

            result = self.computer.maximize_window()
            print(result)
            self.voice.speak(result)
            return True

        # ==================================
        # SWITCH WINDOW
        # ==================================

        elif intent == "switch_window":

            result = self.computer.switch_window()
            print(result)
            self.voice.speak(result)
            return True

        # ==================================
        # SCREENSHOT
        # ==================================

        elif intent == "screenshot":

            result = self.computer.take_screenshot()
            print(result)
            self.voice.speak(
                "Screenshot captured and saved."
                if result.startswith("Screenshot saved:")
                else result
            )
            return True
        
        elif intent == "screen_analyze":

            self.voice.speak(
                "Let me look at your screen."
            )

            answer = self.jarvis_vision.analyze_screen(
                "Describe what is visible on my screen. "
                "If there is an error, explain it and suggest a solution."
            )

            print("\nJARVIS SCREEN ANALYSIS:")
            print(answer)

            self.voice.speak(answer)

            return True
        
        # ======================================
        # AI CODE FIX SUGGESTION
        # ======================================

        elif intent == "screen_fix":

            self.voice.speak(
                "I will inspect the error and suggest a solution."
            )

            answer = self.jarvis_vision.suggest_code_fix()

            print("\nJARVIS DEBUG ANALYSIS:")
            print(answer)

            self.voice.speak(answer)

            return True
        
        # ======================================
        # SOURCE CODE INSPECTION
        # ======================================

        elif intent == "inspect_file":

            filename = question.lower().strip()

            prefixes = [
                "inspect ",
                "read file ",
                "analyze file ",
                "analyse file ",
                "explain file ",
                "check file "
            ]

            for prefix in prefixes:

                if filename.startswith(prefix):
                    filename = filename[len(prefix):].strip()
                    break

            self.voice.speak(
                "Reading your source code."
            )

            answer = self.code_assistant.inspect_file(filename)

            print("\nJARVIS CODE ANALYSIS:")
            print(answer)

            self.voice.speak(answer)

            return True
                # ==================================
        # SEARCH FILES BY NAME
        # ==================================

        elif intent == "search_files":

            query = question.lower().strip()

            prefixes = [
                "find ",
                "search files for ",
                "search file for "
            ]

            for prefix in prefixes:
                if query.startswith(prefix):
                    query = query[len(prefix):].strip()
                    break

            # Remove common filler words
            for filler in ["my ", "the "]:
                if query.startswith(filler):
                    query = query[len(filler):].strip()

            result = self.file_manager.search_files(query)

            print("\nJARVIS FILE SEARCH:")
            print(result)

            self.voice.speak(result)

            return True
                # ==================================
        # SEARCH FILES BY EXTENSION
        # ==================================

        elif intent == "search_extension":

            extension_map = {
                "find java files": ".java",
                "find python files": ".py",
                "find pdf files": ".pdf",
                "find text files": ".txt",
                "find json files": ".json"
            }

            command = question.lower().strip()
            extension = extension_map.get(command)

            if not extension:
                self.voice.speak("I don't recognize that file type.")
                return True

            result = self.file_manager.search_by_extension(extension)

            print("\nJARVIS EXTENSION SEARCH:")
            print(result)

            self.voice.speak(result)

            return True
        return True
       