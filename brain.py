from intent_router import IntentRouter
from computer_control import ComputerControl
from screen_vision import JarvisVision
from code_assistant import CodeAssistant
from file_manager import FileManager
from document_reader import DocumentReader
from document_assistant import JarvisDocumentAssistant


class JarvisBrain:

    def __init__(self, jarvis_ai, jarvis_voice):

        self.ai = jarvis_ai
        self.voice = jarvis_voice

        self.router = IntentRouter()
        self.computer = ComputerControl()
        self.jarvis_vision = JarvisVision()
        self.code_assistant = CodeAssistant(self.ai)

        self.file_manager = FileManager()

        # DOCUMENT ASSISTANT
        self.document_reader = DocumentReader()
        self.document_assistant = JarvisDocumentAssistant()

        self.pending_document_search = False

    # ==========================================
    # DOCUMENT HELPER METHODS
    # ==========================================

    def _load_active_document(self):

        document, message = self.file_manager.get_active_document()

        print("\n", message)

        if not document:
            self.voice.speak(message)
            return None

        content, result = self.document_reader.read_document(document)

        print(result)

        if not content:
            self.voice.speak(result)
            return None

        return content

    def _process_document(self, task):

        content = self._load_active_document()

        if content is None:
            return True

        self.voice.speak("Working on the document. Please wait.")

        if task == "explain":
            answer = self.document_assistant.explain_document(content)
            heading = "DOCUMENT EXPLANATION"

        else:
            answer = self.document_assistant.summarize_document(content)
            heading = "DOCUMENT SUMMARY"

        print(f"\nJARVIS {heading}:\n")
        print(answer)

        self.voice.speak(answer)

        return True

    def _find_in_active_document(self, keyword):

        keyword = keyword.strip().strip('"').strip("'")

        if not keyword:
            self.voice.speak("Please tell me the word you want to find.")
            self.pending_document_search = True
            return True

        content = self._load_active_document()

        if content is None:
            return True

        answer = self.document_assistant.find_in_document(
            content,
            keyword
        )

        print(f"\nJARVIS DOCUMENT SEARCH: {keyword}\n")
        print(answer)

        self.voice.speak(answer)

        return True

    # ==========================================
    # MAIN COMMAND HANDLER
    # ==========================================

    def handle(self, question):

        # Handle the keyword requested by document search
        intent = self.router.detect(question)

        print(f"\nDetected intent: {intent}")

        # Handle pending document search
        if self.pending_document_search:

            self.pending_document_search = False

            # Normal conversation means the user supplied a keyword.
            if intent == "chat":
                return self._find_in_active_document(question)

            # Recognized Jarvis commands continue normally.
            print("Pending document search cancelled by new command.")


        # ======================================
        # CLEAR CONVERSATION
        # ======================================

        if intent == "clear":

            self.ai.clear_memory()

            self.voice.speak("Conversation history cleared.")

            return True

        # ======================================
        # REPEAT ANSWER
        # ======================================

        elif intent == "repeat":

            answer = self.ai.repeat_answer()

            self.voice.speak(answer)

            return True

        # ======================================
        # HELP
        # ======================================

        elif intent == "help":

            help_text = (
                "I can answer questions, open and close applications, "
                "open websites, search Google, play YouTube videos, "
                "control volume and media, inspect files, understand "
                "your screen, read documents, explain documents, "
                "summarize documents and search inside documents."
            )

            self.voice.speak(help_text)

            return True

        # ======================================
        # SHUTDOWN
        # ======================================

        elif intent == "exit":

            self.voice.speak("Shutting down. Goodbye.")

            return False

        # ======================================
        # DOCUMENT EXPLAIN
        # ======================================

        elif intent == "document_explain":

            return self._process_document("explain")

        # ======================================
        # DOCUMENT SUMMARIZE
        # ======================================

        elif intent == "document_summarize":

            return self._process_document("summarize")

        # ======================================
        # DOCUMENT READ
        # ======================================

        elif intent == "document_read":

            content = self._load_active_document()

            if content is not None:

                print("\nJARVIS DOCUMENT CONTENT:\n")
                print(content)

                for start in range(0, len(content), 2500):

                    self.voice.speak(
                        content[start:start + 2500]
                    )

            return True

        # ======================================
        # DOCUMENT FIND
        # ======================================

        elif intent == "document_find":

            command = question.strip()
            lowered = command.lower()

            prefixes = [
                "search this document for ",
                "find a word in this document ",
                "find in this document ",
                "find a word in the document "
            ]

            keyword = ""

            for prefix in prefixes:

                if lowered.startswith(prefix):

                    keyword = command[len(prefix):].strip()
                    break

            if not keyword:

                self.voice.speak(
                    "Which word should I find in the active document?"
                )

                self.pending_document_search = True

                return True

            return self._find_in_active_document(keyword)

        # ======================================
        # YOUTUBE VIDEO PLAYBACK
        # ======================================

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

            if query.endswith(" on youtube"):
                query = query[:-11].strip()

            result = self.computer.play_youtube(query)

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # GOOGLE SEARCH
        # ======================================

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

        # ======================================
        # OPEN FILE
        # ======================================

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

        # ======================================
        # OPEN APPLICATION OR WEBSITE
        # ======================================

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

        # ======================================
        # CLOSE APPLICATION
        # ======================================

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

        # ======================================
        # VOLUME UP
        # ======================================

        elif intent == "volume_up":

            result = self.computer.volume_up()

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # VOLUME DOWN
        # ======================================

        elif intent == "volume_down":

            result = self.computer.volume_down()

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # MUTE
        # ======================================

        elif intent == "mute":

            result = self.computer.mute_volume()

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # UNMUTE
        # ======================================

        elif intent == "unmute":

            result = self.computer.unmute_volume()

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # MEDIA PAUSE
        # ======================================

        elif intent == "media_pause":

            result = self.computer.media_play_pause()

            print(result)
            self.voice.speak("Pause command sent.")

            return True

        # ======================================
        # MEDIA RESUME
        # ======================================

        elif intent == "media_resume":

            result = self.computer.media_play_pause()

            print(result)
            self.voice.speak("Resume command sent.")

            return True

        # ======================================
        # MEDIA TOGGLE
        # ======================================

        elif intent == "media_toggle":

            result = self.computer.media_play_pause()

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # NEXT MEDIA
        # ======================================

        elif intent == "media_next":

            result = self.computer.media_next()

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # PREVIOUS MEDIA
        # ======================================

        elif intent == "media_previous":

            result = self.computer.media_previous()

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # MINIMIZE WINDOW
        # ======================================

        elif intent == "minimize_window":

            result = self.computer.minimize_window()

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # MAXIMIZE WINDOW
        # ======================================

        elif intent == "maximize_window":

            result = self.computer.maximize_window()

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # SWITCH WINDOW
        # ======================================

        elif intent == "switch_window":

            result = self.computer.switch_window()

            print(result)
            self.voice.speak(result)

            return True

        # ======================================
        # SCREENSHOT
        # ======================================

        elif intent == "screenshot":

            result = self.computer.take_screenshot()

            print(result)

            if result.startswith("Screenshot saved:"):
                self.voice.speak("Screenshot captured and saved.")
            else:
                self.voice.speak(result)

            return True

        # ======================================
        # EXPLAIN SCREEN CONTENT
        # ======================================

        elif intent == "screen_explain":

            self.voice.speak("Let me explain what is on your screen.")

            answer = self.jarvis_vision.analyze_screen(
                "Carefully inspect the visible screen content. "
                "Explain what is displayed in simple English. "
                "Explain important terms, concepts, diagrams, "
                "tables and errors where visible. "
                "Organize your explanation clearly. "
                "Do not invent information."
            )

            print("\nJARVIS SCREEN EXPLANATION:")
            print(answer)

            self.voice.speak(answer)

            return True

        # ======================================
        # READ SCREEN CONTENT
        # ======================================

        elif intent == "screen_read":

            self.voice.speak("Reading the visible content.")

            answer = self.jarvis_vision.analyze_screen(
                "Read and transcribe all clearly visible text "
                "on the screen in its natural reading order. "
                "Preserve headings, paragraphs and list order. "
                "Do not summarize or explain. "
                "Do not invent missing words. "
                "Mark unreadable portions as unclear."
            )

            print("\nJARVIS SCREEN READING:")
            print(answer)

            self.voice.speak(answer)

            return True

        # ======================================
        # SUMMARIZE SCREEN CONTENT
        # ======================================

        elif intent == "screen_summarize":

            self.voice.speak("Summarizing the visible content.")

            answer = self.jarvis_vision.analyze_screen(
                "Summarize the visible screen content in simple "
                "English. Identify the main topic, important "
                "points and key conclusions. Use short bullet "
                "points where appropriate. Do not invent facts."
            )

            print("\nJARVIS SCREEN SUMMARY:")
            print(answer)

            self.voice.speak(answer)

            return True

        # ======================================
        # DESCRIBE IMAGE OR DIAGRAM
        # ======================================

        elif intent == "screen_describe":

            self.voice.speak("Analyzing the visible image.")

            answer = self.jarvis_vision.analyze_screen(
                "Describe the visible image, picture, chart or "
                "diagram in detail. Explain its components, "
                "labels, relationships and meaning where "
                "possible. If it contains a chart, explain "
                "the visible trends. Do not guess unclear details."
            )

            print("\nJARVIS IMAGE DESCRIPTION:")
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

            self.voice.speak("Reading your source code.")

            answer = self.code_assistant.inspect_file(filename)

            print("\nJARVIS CODE ANALYSIS:")
            print(answer)

            self.voice.speak(answer)

            return True

        # ======================================
        # SEARCH FILES BY NAME
        # ======================================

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

            for filler in ["my ", "the "]:

                if query.startswith(filler):

                    query = query[len(filler):].strip()

            result = self.file_manager.search_files(query)

            print("\nJARVIS FILE SEARCH:")
            print(result)

            self.voice.speak(result)

            return True

        # ======================================
        # SEARCH FILES BY EXTENSION
        # ======================================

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

                self.voice.speak(
                    "I don't recognize that file type."
                )

                return True

            result = self.file_manager.search_by_extension(extension)

            print("\nJARVIS EXTENSION SEARCH:")
            print(result)

            self.voice.speak(result)

            return True

        # ======================================
        # NORMAL AI CONVERSATION
        # ======================================

        elif intent == "chat":

            answer = self.ai.ask(question)

            self.voice.speak(answer)

            return True

        return True