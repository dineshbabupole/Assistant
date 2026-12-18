import asyncio
import pygame
import edge_tts

from config import VOICE, TEMP_DIR


class JarvisVoice:

    def __init__(self):

        pygame.mixer.init()

    def speak(self, text):

        print(f"\nJarvis: {text}")

        audio_file = TEMP_DIR / "response.mp3"

        asyncio.run(self._generate_audio(text, audio_file))

        try:

            pygame.mixer.music.load(str(audio_file))
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(20)

            pygame.mixer.music.unload()

        finally:

            if audio_file.exists():
                audio_file.unlink()

    async def _generate_audio(self, text, audio_file):

        communicator = edge_tts.Communicate(
            text=text,
            voice=VOICE,
            rate="+0%",
            volume="+0%"
        )

        await communicator.save(str(audio_file))

    def close(self):

        pygame.mixer.quit()