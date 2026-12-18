
import json
import queue
import re
import sys

import sounddevice as sd
from vosk import Model, KaldiRecognizer

from config import (
    MODEL_DIR,
    SAMPLE_RATE,
    CHANNELS,
    WAKE_WORD
)

from ai import JarvisAI
from speech import JarvisVoice
from brain import JarvisBrain


# ==========================================
# AUDIO QUEUE
# ==========================================

audio_queue = queue.Queue(maxsize=30)


def audio_callback(indata, frames, time_info, status):

    if status:
        print(f"Audio status: {status}", file=sys.stderr)

    audio_data = bytes(indata)

    try:
        audio_queue.put_nowait(audio_data)

    except queue.Full:

        try:
            audio_queue.get_nowait()
            audio_queue.put_nowait(audio_data)

        except queue.Empty:
            pass


# ==========================================
# CLEAR AUDIO QUEUE
# ==========================================

def clear_audio_queue():

    while not audio_queue.empty():

        try:
            audio_queue.get_nowait()

        except queue.Empty:
            break


# ==========================================
# TEXT CLEANING
# ==========================================

def clean_text(text):

    return re.sub(
        r"[^a-zA-Z0-9\s']",
        "",
        text
    ).strip().lower()


# ==========================================
# MAIN JARVIS PROGRAM
# ==========================================

def main():

    print("=" * 50)
    print("          JARVIS AI ASSISTANT")
    print("=" * 50)

    if not MODEL_DIR.exists():

        print("\nERROR: Vosk model folder not found.")
        return

    print("\nLoading speech recognition model...")

    model = Model(str(MODEL_DIR))

    print("Initializing AI...")
    jarvis_ai = JarvisAI()

    print("Initializing voice...")
    jarvis_voice = JarvisVoice()

    print("Initializing brain...")
    brain = JarvisBrain(
        jarvis_ai,
        jarvis_voice
    )

    recognizer = KaldiRecognizer(
        model,
        SAMPLE_RATE
    )

    # Two operating states:
    # False = sleeping
    # True  = active

    active_mode = False

    print("\n" + "=" * 50)
    print("JARVIS IS READY")
    print("Say 'Jarvis' to activate.")
    print("Say 'Go to sleep' to deactivate.")
    print("Press Ctrl+C to stop.")
    print("=" * 50)

    try:

        with sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            blocksize=4000,
            dtype="int16",
            channels=CHANNELS,
            callback=audio_callback
        ):

            while True:

                try:

                    audio_data = audio_queue.get(
                        timeout=0.25
                    )

                except queue.Empty:
                    continue

                if not recognizer.AcceptWaveform(audio_data):
                    continue

                result = json.loads(
                    recognizer.Result()
                )

                recognized_text = clean_text(
                    result.get("text", "")
                )

                if not recognized_text:
                    continue

                print(f"\nHeard: {recognized_text}")

                # ==================================
                # SLEEPING MODE
                # ==================================

                if not active_mode:

                    words = recognized_text.split()

                    if WAKE_WORD in words:

                        wake_index = words.index(WAKE_WORD)

                        remaining_words = words[
                            wake_index + 1:
                        ]

                        active_mode = True

                        print("\nJarvis activated.")

                        # Wake word + command together
                        if remaining_words:

                            question = " ".join(
                                remaining_words
                            )

                            print(f"\nYou: {question}")

                            should_continue = brain.handle(
                                question
                            )

                            clear_audio_queue()

                            recognizer = KaldiRecognizer(
                                model,
                                SAMPLE_RATE
                            )

                            if not should_continue:
                                break

                        else:

                            jarvis_voice.speak(
                                "I'm active. What can I do for you?"
                            )

                            clear_audio_queue()

                            recognizer = KaldiRecognizer(
                                model,
                                SAMPLE_RATE
                            )

                        print("\nJARVIS ACTIVE")
                        print("You can speak without saying Jarvis again.")

                # ==================================
                # ACTIVE MODE
                # ==================================

                else:

                    # Sleep command
                    sleep_phrases = [
                        "go to sleep",
                        "go to sleep jarvis",
                        "sleep now",
                        "deactivate jarvis",
                        "stop listening"
                    ]

                    if any(
                        phrase in recognized_text
                        for phrase in sleep_phrases
                    ):

                        active_mode = False

                        jarvis_voice.speak(
                            "Going to sleep. Say Jarvis when you need me."
                        )

                        clear_audio_queue()

                        recognizer = KaldiRecognizer(
                            model,
                            SAMPLE_RATE
                        )

                        print("\nJARVIS SLEEPING")
                        print("Waiting for wake word...")

                        continue

                    # Normal command
                    question = recognized_text

                    print(f"\nYou: {question}")

                    should_continue = brain.handle(
                        question
                    )

                    clear_audio_queue()

                    recognizer = KaldiRecognizer(
                        model,
                        SAMPLE_RATE
                    )

                    if not should_continue:
                        break

                    print("\nJARVIS ACTIVE")
                    print("Listening for your next command...")

    except KeyboardInterrupt:

        print("\n\nStopping Jarvis...")

    except Exception as error:

        print("\nUnexpected error:")
        print(error)

    finally:

        try:
            jarvis_voice.close()

        except Exception:
            pass

        print("\nJarvis stopped.")
        print("Goodbye!")


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
