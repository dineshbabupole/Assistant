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


def clear_audio_queue():

    while not audio_queue.empty():

        try:
            audio_queue.get_nowait()
        except queue.Empty:
            break


def clean_text(text):

    return re.sub(r"[^a-zA-Z0-9\s']", "", text).strip().lower()


def main():

    print("=" * 45)
    print("          JARVIS VOICE ASSISTANT")
    print("=" * 45)

    if not MODEL_DIR.exists():
        print("ERROR: Vosk model folder was not found.")
        print("Place the downloaded model inside the Jarvis folder.")
        return

    print("\nLoading speech recognition model...")

    model = Model(str(MODEL_DIR))

    print("Loading AI...")
    jarvis_ai = JarvisAI()

    print("Loading voice...")
    jarvis_voice = JarvisVoice()

    recognizer = KaldiRecognizer(model, SAMPLE_RATE)

    waiting_for_command = False
    command_deadline = None

    print("\nJarvis is ready.")
    print("Say 'Jarvis' to wake me up.")
    print("Press Ctrl+C to stop.\n")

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
                    audio_data = audio_queue.get(timeout=0.25)

                except queue.Empty:

                    if (
                        waiting_for_command
                        and command_deadline is not None
                        and time.monotonic() > command_deadline
                    ):
                        waiting_for_command = False
                        command_deadline = None
                        recognizer = KaldiRecognizer(model, SAMPLE_RATE)
                        print("\nWaiting for 'Jarvis'...")

                    continue

                if not recognizer.AcceptWaveform(audio_data):
                    continue

                result = json.loads(recognizer.Result())
                recognized_text = clean_text(result.get("text", ""))

                if not recognized_text:
                    continue

                print(f"\nHeard: {recognized_text}")

                # Wake-word mode
                if not waiting_for_command:

                    words = recognized_text.split()

                    if WAKE_WORD in words:

                        wake_index = words.index(WAKE_WORD)
                        remaining_words = words[wake_index + 1:]

                        waiting_for_command = True
                        command_deadline = time.monotonic() + 10

                        print("\nJarvis activated.")

                        if remaining_words:

                            question = " ".join(remaining_words)

                            waiting_for_command = False
                            command_deadline = None

                            answer = jarvis_ai.ask(question)
                            jarvis_voice.speak(answer)

                            clear_audio_queue()
                            recognizer = KaldiRecognizer(
                                model,
                                SAMPLE_RATE
                            )

                            print("\nWaiting for 'Jarvis'...")

                        else:

                            jarvis_voice.speak("Yes? I'm listening.")

                            clear_audio_queue()
                            recognizer = KaldiRecognizer(
                                model,
                                SAMPLE_RATE
                            )

                            print("\nListening for your request...")

                # Command mode
                else:

                    waiting_for_command = False
                    command_deadline = None

                    question = recognized_text

                    print(f"\nYou: {question}")

                    answer = jarvis_ai.ask(question)

                    jarvis_voice.speak(answer)

                    clear_audio_queue()

                    recognizer = KaldiRecognizer(
                        model,
                        SAMPLE_RATE
                    )

                    print("\nWaiting for 'Jarvis'...")

    except KeyboardInterrupt:

        print("\nStopping Jarvis...")

    except Exception as error:

        print(f"\nUnexpected error: {error}")

    finally:

        jarvis_voice.close()
        print("Jarvis stopped.")


if __name__ == "__main__":
    main()