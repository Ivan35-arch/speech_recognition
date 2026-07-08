"""
main.py
-------
Streamlit UI and application loop for the Interactive Speech Assistant.

Continuous listening design note:
Streamlit reruns the whole script top-to-bottom on every interaction; it
isn't built for a literal `while True` background loop (that would freeze
the UI thread and block Streamlit's event handling). Instead, this app
uses a session_state flag ("listening") and st.rerun(): each rerun performs
ONE listen -> think -> speak cycle, then triggers the next rerun. This
gives the effect of continuous listening while keeping the UI responsive
and able to react to the Stop button or an exit phrase.
"""

import streamlit as st
import datetime

from stt_handler import SpeechHandler
from llm import GeminiAssistant
from text_to_speech import VoiceEngine

LOG_FILE = "conversation_history.txt"
EXIT_WORDS = {"exit", "quit", "goodbye"}

st.set_page_config(page_title="Speech Assistant", page_icon="🎙️", layout="centered")


def log_turn(role: str, text: str):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {role}: {text}\n")


# Cached so the mic, Gemini session, and TTS engine are created once per app
# session, not re-initialized on every rerun.
@st.cache_resource
def get_stt_handler():
    return SpeechHandler()


@st.cache_resource
def get_llm():
    return GeminiAssistant()


@st.cache_resource
def get_tts():
    return VoiceEngine()


# --- Session state setup ---
if "conversation" not in st.session_state:
    st.session_state.conversation = []
if "listening" not in st.session_state:
    st.session_state.listening = False
if "status" not in st.session_state:
    st.session_state.status = "Idle"

# --- Sidebar controls ---
with st.sidebar:
    st.header("Controls")
    if st.button("🔄 Reset Conversation"):
        st.session_state.conversation = []
        try:
            get_llm().reset()
        except Exception:
            pass
        st.session_state.status = "Conversation reset"
        st.rerun()

    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            log_contents = f.read()
    except FileNotFoundError:
        log_contents = ""

    st.download_button(
        "⬇️ Download Conversation Log",
        data=log_contents,
        file_name=LOG_FILE,
        mime="text/plain",
        disabled=not log_contents,
    )

st.title("🎙️ Interactive Speech Assistant")
st.caption("Say **exit**, **quit**, or **goodbye** to end the conversation.")

col1, col2 = st.columns(2)
with col1:
    if st.button("▶️ Start Listening", disabled=st.session_state.listening, use_container_width=True):
        st.session_state.listening = True
        st.session_state.status = "Starting..."
        st.rerun()
with col2:
    if st.button("⏹️ Stop", disabled=not st.session_state.listening, use_container_width=True):
        st.session_state.listening = False
        st.session_state.status = "Stopped by user"
        st.rerun()

status_placeholder = st.empty()
status_placeholder.info(f"Status: {st.session_state.status}")

# --- Conversation display ---
for turn in st.session_state.conversation:
    with st.chat_message(turn["role"]):
        st.write(turn["text"])

# --- One listen/respond cycle per rerun while "listening" is True ---
if st.session_state.listening:
    try:
        stt = get_stt_handler()
        llm = get_llm()
        tts = get_tts()
    except Exception as e:
        st.error(f"Startup error: {e}")
        st.session_state.listening = False
        st.stop()

    status_placeholder.info("🎧 Listening...")
    text, result_status = stt.listen_and_transcribe()

    if result_status == "timeout":
        status_placeholder.warning("No speech detected — still listening...")
        st.rerun()

    elif result_status == "unclear":
        status_placeholder.warning("Didn't catch that clearly — please repeat.")
        st.rerun()

    elif result_status.startswith("api_error"):
        st.error(f"Speech recognition service error: {result_status}")
        st.session_state.listening = False
        st.session_state.status = "Stopped due to error"

    elif result_status == "success":
        st.session_state.conversation.append({"role": "user", "text": text})
        log_turn("User", text)

        if text.strip().lower() in EXIT_WORDS:
            farewell = "Goodbye! Ending our conversation now."
            st.session_state.conversation.append({"role": "assistant", "text": farewell})
            log_turn("Assistant", farewell)
            st.session_state.listening = False
            st.session_state.status = "Conversation ended"
            tts.speak(farewell)
            st.rerun()
        else:
            status_placeholder.info("🤔 Thinking...")
            reply = llm.get_response(text)
            st.session_state.conversation.append({"role": "assistant", "text": reply})
            log_turn("Assistant", reply)

            status_placeholder.info("🔊 Speaking...")
            tts.speak(reply)
            st.rerun()
