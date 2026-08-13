"""
voice.py

Handles speech capture and offline transcription for the game's voice
control system. A short audio clip is recorded from the microphone,
transcribed locally with Faster-Whisper, and matched against a small
vocabulary of valid game commands using fuzzy string matching.

This module is designed to degrade gracefully: if optional dependencies
(sounddevice, faster-whisper, pygame) are missing, the relevant features
are simply disabled instead of raising import errors.
"""

import importlib.util
import importlib
import tempfile
import wave
from difflib import get_close_matches

import numpy as np

# ----------------------------
# Check sounddevice
# ----------------------------
_sounddevice_spec = importlib.util.find_spec("sounddevice")
if _sounddevice_spec is not None:
    sd = importlib.import_module("sounddevice")
    _SD_AVAILABLE = True
else:
    sd = None
    _SD_AVAILABLE = False

# ----------------------------
# Check Faster-Whisper
# ----------------------------
_faster_whisper_spec = importlib.util.find_spec("faster_whisper")
if _faster_whisper_spec is not None:
    _fw_module = importlib.import_module("faster_whisper")
    WhisperModel = getattr(_fw_module, "WhisperModel", None)
    _FW_AVAILABLE = WhisperModel is not None
else:
    WhisperModel = None
    _FW_AVAILABLE = False

# ----------------------------
# Check pygame
# ----------------------------
try:
    import pygame
    _PYGAME_AVAILABLE = True
except ImportError:
    _PYGAME_AVAILABLE = False


# ----------------------------
# Load Faster-Whisper Model
# ----------------------------
if _FW_AVAILABLE:
    print("Loading Faster-Whisper model...")

    model = WhisperModel(
        "tiny",
        device="cpu",
        compute_type="int8"
    )

    print("Model loaded.")

else:
    model = None
    print("Faster-Whisper is not available.")


# ----------------------------
# Valid Commands
# ----------------------------
# NOTE: "exit" was previously missing here even though main.py listens for
# it ("elif "exit" in command"). Without it in this list, get_command()
# could never return "exit", so saying "exit" during gameplay silently did
# nothing. Added below so voice-exit actually works.
VALID_COMMANDS = [
    "left",
    "right",
    "up",
    "down",
    "pause",
    "resume",
    "exit"
]


# ----------------------------
# Find Closest Command
# ----------------------------
def get_command(text, extra_words=None):
    """Return the closest matching valid command found in `text`.

    Splits the transcribed text into words and fuzzy-matches each one
    against VALID_COMMANDS (plus any `extra_words`). Returns the first
    match found, or "" if no word is close enough to any valid word.

    `extra_words` lets a caller temporarily widen the vocabulary — e.g.
    the game passes the current quiz answer in here while a question is
    active, since answers like "delhi" or "seven" aren't movement
    commands and would otherwise be silently discarded.
    """

    words = text.lower().split()
    vocabulary = VALID_COMMANDS + list(extra_words or [])

    for word in words:
        match = get_close_matches(
            word,
            vocabulary,
            n=1,
            cutoff=0.75
        )

        if match:
            return match[0]

    return ""


# ----------------------------
# Lower Game Volume While Listening
# ----------------------------
def _duck_game_audio():
    """Temporarily lower background music volume so it doesn't drown out
    the player's voice while we're recording. Returns the previous volume
    so it can be restored afterwards, or None if there's nothing to duck.
    """

    if not _PYGAME_AVAILABLE or not pygame.mixer.get_init():
        return None

    previous_volume = pygame.mixer.music.get_volume()
    pygame.mixer.music.set_volume(0.05)

    return previous_volume


def _restore_game_audio(previous_volume):
    """Restore background music volume after listening has finished."""

    if previous_volume is not None and _PYGAME_AVAILABLE and pygame.mixer.get_init():
        pygame.mixer.music.set_volume(previous_volume)


# ----------------------------
# Record Audio
# ----------------------------
def record_audio(duration=2.0, sample_rate=16000):
    """Record `duration` seconds of mono audio from the default microphone."""

    if not _SD_AVAILABLE:
        raise RuntimeError("sounddevice is not installed.")

    print("Listening...")

    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype=np.int16
    )

    sd.wait()

    return audio


# ----------------------------
# Save Audio
# ----------------------------
def save_audio(audio, sample_rate=16000):
    """Write recorded audio samples to a temporary WAV file and return its path."""

    temp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")

    with wave.open(temp.name, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio.tobytes())

    return temp.name


# ----------------------------
# Listen for Commands
# ----------------------------
def listen(extra_words=None):
    """Record a short clip, transcribe it, and return a recognized command.

    Returns one of VALID_COMMANDS (or one of `extra_words`, if provided),
    or "" if nothing recognizable was heard (including on error, so a
    microphone/model hiccup never crashes the caller's loop).
    """

    previous_volume = _duck_game_audio()

    try:

        audio = record_audio()

        filename = save_audio(audio)

        # Include any extra expected words (e.g. the current quiz answer)
        # in the prompt hint too, so Whisper is more likely to transcribe
        # them correctly in the first place, not just match them after.
        prompt_words = "left right up down pause resume exit"
        if extra_words:
            prompt_words += " " + " ".join(extra_words)

        segments, info = model.transcribe(
            filename,
            language="en",
            beam_size=1,
            temperature=0.0,
            vad_filter=True,
            initial_prompt=f"The valid words are {prompt_words}."
        )

        text = " ".join(segment.text for segment in segments)
        text = text.lower().strip()

        print("Heard:", text)

        command = get_command(text, extra_words)

        if command:
            print("Recognized:", command)
            return command

        print("Unknown command")

        return ""

    except Exception as e:

        print("Voice recognition error:", e)
        return ""

    finally:

        _restore_game_audio(previous_volume)
