"""
speaker.py

Thin wrapper around pyttsx3 for text-to-speech feedback (e.g. "Correct
answer", "Time is up"). Errors from the underlying audio driver are
caught so a TTS glitch never crashes the game.
"""

import pyttsx3

engine = pyttsx3.init()

engine.setProperty("rate", 160)


def speak(text):
    """Speak `text` aloud. Silently does nothing for empty text, and
    swallows any TTS/audio-driver error so it never crashes the caller.
    """
    if not text:
        return
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print("Speech error:", e)
