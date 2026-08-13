"""
test_voice.py

Standalone diagnostic script (not used by the game itself) to check that
the microphone and Google speech-recognition API are working before
troubleshooting the full game. Run directly with:

    python test_voice.py
"""

import speech_recognition as sr

r = sr.Recognizer()

try:
    with sr.Microphone() as source:
        print("Speak now...")
        r.adjust_for_ambient_noise(source, duration=2)

        try:
            # timeout stops it from waiting forever if you never speak
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
        except sr.WaitTimeoutError:
            print("No speech detected, timed out.")
            audio = None

    if audio is not None:
        try:
            text = r.recognize_google(audio, language="en-IN")
            print("You said:", text)
        except sr.UnknownValueError:
            print("Could not understand audio")
        except sr.RequestError as e:
            print("Could not request results (check internet connection):", e)

except OSError as e:
    # Raised when no microphone is found/available
    print("Microphone Error:", e)
