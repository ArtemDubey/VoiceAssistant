import asyncio
import edge_tts
import pygame


async def speak(text_to_speak):
    voice = "uk-UA-OstapNeural"

    comm = edge_tts.Communicate(
        text_to_speak,
        voice
    )
    await comm.save("sound1.mp3")


def say(text_to_speak):
    asyncio.run(speak(text_to_speak))

    pygame.mixer.init()

    pygame.mixer.music.load("sound1.mp3")
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    pygame.mixer.music.unload()