"""
text_to_speech.py
------------------
Handles converting assistant text replies into spoken audio output using
pyttsx3 (fully offline, no API calls required).
"""

import threading
import pyttsx3


class VoiceEngine:
    """Wraps pyttsx3 for offline text-to-speech playback."""

    def __init__(self, rate=175, volume=1.0, voice_index=None):
        """
        rate: words per minute
        volume: 0.0 to 1.0
        voice_index: optional index into available system voices (see list_voices)
        """
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", rate)
        self.engine.setProperty("volume", volume)

        if voice_index is not None:
            voices = self.engine.getProperty("voices")
            if 0 <= voice_index < len(voices):
                self.engine.setProperty("voice", voices[voice_index].id)

        # pyttsx3's engine is not thread-safe; guard concurrent calls to speak().
        self._lock = threading.Lock()

    def speak(self, text: str):
        """Blocks until the given text has been fully spoken."""
        with self._lock:
            self.engine.say(text)
            self.engine.runAndWait()

    def list_voices(self):
        """Returns [(index, name), ...] for available system TTS voices."""
        voices = self.engine.getProperty("voices")
        return [(i, v.name) for i, v in enumerate(voices)]
