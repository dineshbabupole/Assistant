from pathlib import Path
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "model"
TEMP_DIR = BASE_DIR / "temp"

TEMP_DIR.mkdir(exist_ok=True)

load_dotenv(BASE_DIR / ".env")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
AI_MODEL = "openrouter/auto"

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
Do not claim to have performed actions on the computer.
You are currently a conversational assistant and cannot control
the user's computer yet.
"""