
from pathlib import Path
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

MODEL_DIR = BASE_DIR / "model"
TEMP_DIR = BASE_DIR / "temp"

TEMP_DIR.mkdir(exist_ok=True)

load_dotenv(BASE_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

SAMPLE_RATE = 16000
CHANNELS = 1

WAKE_WORD = "jarvis"

VOICE = "en-US-AriaNeural"

SYSTEM_PROMPT = """
You are Jarvis, a helpful personal AI assistant.

Speak naturally and clearly.
Use simple English unless the user asks for technical detail.
Be concise when answering ordinary questions.
For programming questions, explain the reasoning step by step.

You are an AI-powered desktop assistant.
You can perform computer operations only through
the tools and functions provided by your Python application.

Never claim to have performed an action unless
the application confirms that it succeeded.
"""
