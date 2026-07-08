# 🎙️ Interactive Speech Recognition and Conversational AI Assistant

A real-time, voice-activated AI assistant built with Streamlit. It continuously listens via the microphone, transcribes speech to text, sends it to Google Gemini for a response, speaks the reply back via offline text-to-speech, and logs the full conversation to a text file.

## Features

- **Continuous voice interaction** — listen → transcribe → think → speak, on a loop
- **Context-aware conversation** — maintains a sliding window of recent turns so Gemini remembers the conversation so far
- **Offline text-to-speech** — audio output via `pyttsx3`, no external TTS API required
- **Session logging** — every user/assistant turn is timestamped and appended to `conversation_history.txt`
- **Graceful exit** — saying "exit", "quit", or "goodbye" ends the session cleanly
- **Streamlit GUI** — start/stop controls, live conversation view, log download, and conversation reset

## Project Structure

```
SpeechAssistant/
├── .env                      # Stores GEMINI_API_KEY (not committed to version control)
├── requirements.txt          # Package dependencies
├── main.py                   # Streamlit app: UI, session state, and the listen/respond loop
├── stt_handler.py            # SpeechHandler class — microphone access and speech-to-text
├── llm.py                    # GeminiAssistant class — Gemini API calls and history window
├── text_to_speech.py         # VoiceEngine class — offline TTS via pyttsx3
└── conversation_history.txt  # Generated at runtime; stores session logs
```

> **Note:** The speech-to-text module is named `stt_handler.py` rather than `speech_recognition.py`. That name would collide with the third-party `SpeechRecognition` package (imported as `import speech_recognition as sr`), since Python resolves local project files before installed packages — using the original name would break every import of the real library.

## Requirements

- Python 3.9+
- A working microphone
- A free [Google Gemini API key](https://aistudio.google.com/app/apikey)
- (Windows) PyAudio installs via prebuilt wheel with `pip`
- (Linux) `portaudio` must be installed at the OS level first: `sudo apt install portaudio19-dev`

## Setup

1. **Clone/copy the project** into a folder, e.g. `SpeechAssistant/`.

2. **Create a virtual environment** (recommended):
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Add your Gemini API key** to `.env`:
   ```
   GEMINI_API_KEY=your_actual_key_here
   ```

5. **Run the app:**
   ```powershell
   streamlit run main.py
   ```

## Usage

1. Click **▶️ Start Listening**.
2. Speak naturally once you see the **🎧 Listening...** status.
3. The assistant transcribes your speech, sends it to Gemini, displays and speaks the reply, then automatically listens again.
4. Click **⏹️ Stop** at any time, or say **"exit"**, **"quit"**, or **"goodbye"** to end the session.
5. Use the sidebar to **reset** the conversation or **download** the session log.

## How the Continuous Loop Works

Streamlit reruns the entire script on every interaction rather than supporting a true background `while True` loop (which would freeze the UI thread). This app works around that using:

- `st.session_state.listening` — a flag tracking whether the assistant should keep listening
- `st.rerun()` — triggered after each listen/respond cycle to start the next one
- `@st.cache_resource` — keeps the microphone, Gemini chat session, and TTS engine alive across reruns instead of re-initializing them every cycle

Each rerun performs exactly one listen → transcribe → respond → speak cycle, which gives the effect of continuous conversation while keeping the UI responsive to the Stop button.

## Conversation Logging

Every turn is appended to `conversation_history.txt` in the format:

```
[2026-07-08 14:32:10] User: what's the weather like today
[2026-07-08 14:32:13] Assistant: I don't have live weather access, but I can help with...
```

## Troubleshooting

| Issue | Likely Cause |
|---|---|
| `GEMINI_API_KEY not found` error | `.env` file missing or key not set |
| No microphone detected | Check OS permissions / default input device |
| `PyAudio` fails to install (Linux) | Install `portaudio19-dev` before retrying pip install |
| Speech not recognized | Try adjusting `energy_threshold` in `SpeechHandler`, or reduce background noise |
| Assistant doesn't stop on "exit" | Make sure the exact word is transcribed clearly; check `EXIT_WORDS` in `main.py` |

## Tech Stack

- **Streamlit** — GUI and application loop
- **SpeechRecognition + PyAudio** — microphone capture and speech-to-text
- **google-generativeai** — Gemini API connectivity
- **pyttsx3** — offline text-to-speech
- **python-dotenv** — environment variable management
