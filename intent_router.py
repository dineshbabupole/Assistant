
class IntentRouter:

    def detect(self, text):

        text = text.lower().strip()

        # CLEAR CONVERSATION
        clear_phrases = [
            "clear conversation",
            "clear our conversation",
            "forget this conversation",
            "clear chat",
            "reset conversation"
        ]

        if any(p in text for p in clear_phrases):
            return "clear"

        # REPEAT
        repeat_phrases = [
            "repeat that",
            "say that again",
            "repeat your answer",
            "repeat it"
        ]

        if any(p in text for p in repeat_phrases):
            return "repeat"

        # HELP
        help_phrases = [
            "what can you do",
            "help me",
            "show your commands",
            "what are your commands"
        ]

        if any(p in text for p in help_phrases):
            return "help"

        # SHUTDOWN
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

        # VOLUME UP
        volume_up_phrases = [
            "increase volume",
            "volume up",
            "turn up volume",
            "make it louder",
            "increase the sound",
            "louder"
        ]

        if text in volume_up_phrases:
            return "volume_up"

        # VOLUME DOWN
        volume_down_phrases = [
            "decrease volume",
            "volume down",
            "turn down volume",
            "make it quieter",
            "lower the volume",
            "reduce volume",
            "quieter"
        ]

        if text in volume_down_phrases:
            return "volume_down"

        # MUTE
        mute_phrases = [
            "mute",
            "mute volume",
            "mute sound",
            "turn off sound"
        ]

        if text in mute_phrases:
            return "mute"

        # UNMUTE
        unmute_phrases = [
            "unmute",
            "unmute volume",
            "turn on sound",
            "restore sound"
        ]

        if text in unmute_phrases:
            return "unmute"

        # MEDIA PLAY / PAUSE
        pause_phrases = [
            "pause",
            "pause video",
            "pause music",
            "pause playback",
            "stop"
        ]

        if text in pause_phrases:
            return "media_pause"

        resume_phrases = [
            "resume",
            "resume video",
            "resume music",
            "continue video",
            "continue music"
        ]

        if text in resume_phrases:
            return "media_resume"

        toggle_phrases = [
            "play pause",
            "play or pause",
            "toggle playback"
        ]

        if text in toggle_phrases:
            return "media_toggle"

        # NEXT MEDIA
        next_phrases = [
            "next",
            "next video",
            "next song",
            "next track"
        ]

        if text in next_phrases:
            return "media_next"

        # PREVIOUS MEDIA
        previous_phrases = [
            "previous",
            "previous video",
            "previous song",
            "previous track",
            "go back"
        ]

        if text in previous_phrases:
            return "media_previous"
        
        # MINIMIZE WINDOW
        minimize_phrases = [
            "minimize window",
            "minimize this",
            "hide this",
            "hide window",
            "put this down"
        ]

        if text in minimize_phrases:
            return "minimize_window"

        # MAXIMIZE WINDOW
        maximize_phrases = [
            "maximize window",
            "maximize this",
            "make it full screen",
            "make this full screen",
            "expand window",
            "full screen"
        ]

        if text in maximize_phrases:
            return "maximize_window"

        # SWITCH WINDOW
        switch_phrases = [
            "switch window",
            "change window",
            "switch app",
            "change application",
            "go to next window",
            "show other window"
        ]

        if text in switch_phrases:
            return "switch_window"
                # ======================================
        # DOCUMENT COMMANDS
        # ======================================

        # EXPLAIN DOCUMENT
        explain_document_phrases = [
            "explain this document",
            "explain the document",
            "explain active document",
            "explain this file"
        ]

        if text in explain_document_phrases:
            return "document_explain"

        # SUMMARIZE DOCUMENT
        summarize_document_phrases = [
            "summarize this document",
            "summarise this document",
            "summarize the document",
            "summarise the document",
            "summarize active document",
            "game"
        ]

        if text in summarize_document_phrases:
            return "document_summarize"

        # READ DOCUMENT
        read_document_phrases = [
            "read this document",
            "read the document",
            "read active document"
        ]

        if text in read_document_phrases:
            return "document_read"

        # FIND WORD IN DOCUMENT
        find_document_phrases = [
            "find a word in this document",
            "find in this document",
            "search this document for",
            "find a word in the document"
        ]

        if (
            text in find_document_phrases
            or text.startswith("search this document for ")
        ):
            return "document_find"
        
        # ======================================
        # SMART FILE SEARCH
        # ======================================

        # Search by file extension
        extension_phrases = [
            "find java files",
            "find python files",
            "find pdf files",
            "find text files",
            "find json files"
        ]

        if text in extension_phrases:
            return "search_extension"

        # Search by filename
        file_search_prefixes = [
            "find ",
            "search files for ",
            "search file for "
        ]

        if any(text.startswith(p) for p in file_search_prefixes):
            return "search_files"

        # ======================================
        # SOURCE CODE INSPECTION
        # ======================================

        inspect_prefixes = [
            "inspect ",
            "read file ",
            "analyze file ",
            "analyse file ",
            "explain file ",
            "check file "
        ]

        if any(text.startswith(p) for p in inspect_prefixes):
            return "inspect_file"
        
       
        # ======================================
        # UNIVERSAL SCREEN COMMANDS
        # ======================================

        explain_phrases = [
            "explain this",
            "explain this page",
            "explain what is on my screen",
            "explain this content",
            "explain the screen"
        ]

        if text in explain_phrases:
            return "screen_explain"

        read_phrases = [
            "read this",
            "read this page",
            "read the screen",
            "read what's on my screen",
            "read what is on my screen",
            "read this content"
        ]

        if text in read_phrases:
            return "screen_read"

        summarize_phrases = [
            "summarize this",
            "summarize this page",
            "summarize my screen",
            "summarize this content",
            "give me a summary",
            "summarise this",
            
        ]

        if text in summarize_phrases:
            return "screen_summarize"

        describe_phrases = [
            "describe this image",
            "describe this picture",
            "describe this diagram",
            "describe what you see",
            "describe this"
        ]

        if text in describe_phrases:
            return "screen_describe"

        screen_phrases = [
            "analyze my screen",
            "analyse my screen",
            "analyze screen",
            "check my screen",
            "look at my screen",
            "what is on my screen",
            "what is on the screen",
            "read my screen",
            "describe my screen",
            "explain my screen",
            "understand my screen",
            "explain this error",
            "what is this error",
            "help me with this error",
            "check this error",
            "read this error",
            "what am i seeing"
        ]

        if text in screen_phrases:
            return "screen_analyze"

        
        # ======================================
        # AI CODE FIX SUGGESTION
        # ======================================

        fix_phrases = [
            "fix this error",
            "fix the error",
            "debug this code",
            "debug this error",
            "find the bug",
            "find the error",
            "suggest a fix",
            "help me fix this",
            "solve this error",
            "why is my code failing",
            "what is wrong with my code"
        ]

        if text in fix_phrases:
            return "screen_fix"


        # YOUTUBE PLAYBACK
        youtube_phrases = [
            "play video ",
            "play song ",
            "play music ",
            "play "
        ]

        if any(text.startswith(p) for p in youtube_phrases):
            return "youtube_play"

        # GOOGLE SEARCH
        search_phrases = [
            "search google for ",
            "search for ",
            "google "
        ]

        if any(text.startswith(p) for p in search_phrases):
            return "google_search"

        # CLOSE APPLICATION
        close_phrases = [
            "close ",
            "exit "
        ]

        if any(text.startswith(p) for p in close_phrases):
            return "close_app"
        # OPEN FILE
        open_file_phrases = [
            "open file ",
            "open the file ",
            "open my file "
        ]

        if any(text.startswith(p) for p in open_file_phrases):
            return "open_file"
        # OPEN APPLICATION OR WEBSITE
        open_phrases = [
            "open ",
            "launch ",
            "start "
        ]

        if any(text.startswith(p) for p in open_phrases):
            return "open_app"
        # SCREENSHOT
        screenshot_phrases = [
            "take screenshot",
            "take a screenshot",
            "capture screen",
            "capture my screen",
            "take a picture of my screen",
            "screenshot"
        ]

        if text in screenshot_phrases:
            return "screenshot"
        return "chat"
