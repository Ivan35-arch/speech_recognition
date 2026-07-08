"""
stt_handler.py
--------------
Handles microphone access and speech-to-text transcription.

NOTE: This file used to be named speech_recognition.py. That name collides
with the third-party `SpeechRecognition` package (imported as
`import speech_recognition as sr`), because Python resolves imports from
the current project directory before site-packages. Keep this file named
stt_handler.py (or anything other than speech_recognition.py) so the
import below always resolves to the real library.
"""

import speech_recognition as sr


class SpeechHandler:
    """Wraps the SpeechRecognition library for continuous listen -> transcribe cycles."""

    def __init__(self, energy_threshold=300, pause_threshold=0.8, timeout=5, phrase_time_limit=15):
        """
        energy_threshold: minimum audio energy to consider for recording (auto-adjusted below)
        pause_threshold: seconds of silence before a phrase is considered complete
        timeout: seconds to wait for speech to start before giving up on this listen cycle
        phrase_time_limit: max seconds for a single phrase, to avoid runaway recordings
        """
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = energy_threshold
        self.recognizer.pause_threshold = pause_threshold
        self.timeout = timeout
        self.phrase_time_limit = phrase_time_limit
        self.microphone = sr.Microphone()

        # Calibrate once for ambient noise so the mic isn't overly sensitive to background hum.
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

    def listen_and_transcribe(self):
        """
        Listens for one utterance and transcribes it via Google's free web speech API.

        Returns a tuple: (text_or_None, status)
        status is one of: "success", "timeout", "unclear", "api_error: <detail>"
        """
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source,
                    timeout=self.timeout,
                    phrase_time_limit=self.phrase_time_limit,
                )
        except sr.WaitTimeoutError:
            return None, "timeout"

        try:
            text = self.recognizer.recognize_google(audio)
            return text, "success"
        except sr.UnknownValueError:
            # Audio was captured but speech was not understood
            return None, "unclear"
        except sr.RequestError as e:
            # API was unreachable or returned an error
            return None, f"api_error: {e}"
