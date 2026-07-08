"""
llm.py
------
Handles connectivity to the Google Gemini API and maintains a bounded
conversation history window so context grows without the prompt becoming
unbounded over a long session.
"""

import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


class GeminiAssistant:
    """Wraps a Gemini chat session with automatic history trimming."""

    def __init__(self, model_name="gemini-1.5-flash", max_history_turns=10, system_prompt=None):
        """
        model_name: which Gemini model to call
        max_history_turns: number of (user, model) turn PAIRS to retain; older turns are dropped
        system_prompt: persona / behavior instructions for the assistant
        """
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY not found. Make sure it's set in your .env file."
            )
        genai.configure(api_key=api_key)

        self.system_prompt = system_prompt or (
            "You are a helpful, concise voice assistant. Keep replies short and "
            "conversational (1-3 sentences) since they will be read aloud via text-to-speech."
        )

        self.model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=self.system_prompt,
        )

        self.max_history_turns = max_history_turns
        self.chat = self.model.start_chat(history=[])

    def _trim_history(self):
        """Keeps only the most recent N turns (user+model pairs) to bound context size."""
        max_messages = self.max_history_turns * 2
        if len(self.chat.history) > max_messages:
            self.chat.history = self.chat.history[-max_messages:]

    def get_response(self, user_text: str) -> str:
        """Sends user_text to Gemini and returns the reply text, trimming history afterward."""
        try:
            response = self.chat.send_message(user_text)
            self._trim_history()
            return response.text.strip()
        except Exception as e:
            return f"Sorry, I ran into an error contacting Gemini: {e}"

    def reset(self):
        """Clears conversation memory, starting a fresh chat session."""
        self.chat = self.model.start_chat(history=[])

    def get_history_as_list(self):
        """Returns history as a list of {'role': ..., 'text': ...} dicts for logging/UI use."""
        result = []
        for msg in self.chat.history:
            role = msg.role
            text = "".join(part.text for part in msg.parts if hasattr(part, "text"))
            result.append({"role": role, "text": text})
        return result
