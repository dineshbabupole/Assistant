
import json
import queue
import re
import sys
import time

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

    # Check model directory
    if not MODEL_DIR.exists():

        print("\nERROR: Vosk model folder not found.")
        print("Check your model directory.")
        return

    # Load speech recognition model
    print("\nLoading speech recognition model...")

    model = Model(str(MODEL_DIR))

    # Initialize AI
    print("Initializing AI...")

    jarvis_ai = JarvisAI()

    # Initialize voice
    print("Initializing voice...")

    jarvis_voice = JarvisVoice()

    # Initialize brain
    print("Initializing Jarvis brain...")

    brain = JarvisBrain(
        jarvis_ai,
        jarvis_voice
    )

    # Initialize recognizer
    recognizer = KaldiRecognizer(
        model,
        SAMPLE_RATE
    )

    waiting_for_command = False
    command_deadline = None

    print("\n" + "=" * 50)
    print("JARVIS IS READY")
    print("Say 'Jarvis' to activate.")
    print("Press Ctrl+C to stop.")
    print("=" * 50)

    try:

        # Start microphone
        with sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            blocksize=4000,
            dtype="int16",
            channels=CHANNELS,
            callback=audio_callback
        ):

            while True:

                # Check command timeout
                if (
                    waiting_for_command
                    and command_deadline is not None
                    and time.monotonic() > command_deadline
                ):

                    waiting_for_command = False
                    command_deadline = None

                    recognizer = KaldiRecognizer(
                        model,
                        SAMPLE_RATE
                    )

                    print("\nCommand timed out.")
                    print("Waiting for 'Jarvis'...")

                # Get microphone audio
                try:

                    audio_data = audio_queue.get(
                        timeout=0.25
                    )

                except queue.Empty:
                    continue

                # Process speech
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
                # WAKE WORD DETECTION
                # ==================================

                if not waiting_for_command:

                    words = recognized_text.split()

                    if WAKE_WORD in words:

                        wake_index = words.index(WAKE_WORD)

                        remaining_words = words[
                            wake_index + 1:
                        ]

                        print("\nJarvis activated.")

                        # Wake word and command together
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

                            print("\nWaiting for 'Jarvis'...")

                        # Wake word alone
                        else:

                            waiting_for_command = True

                            command_deadline = (
                                time.monotonic() + 10
                            )

                            jarvis_voice.speak(
                                "Yes? I'm listening."
                            )

                            clear_audio_queue()

                            recognizer = KaldiRecognizer(
                                model,
                                SAMPLE_RATE
                            )

                            print("\nListening for your command...")

                # ==================================
                # COMMAND MODE
                # ==================================

                else:

                    waiting_for_command = False
                    command_deadline = None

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

                    print("\nWaiting for 'Jarvis'...")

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
