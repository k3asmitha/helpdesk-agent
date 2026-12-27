import io, wave
from functools import lru_cache
from groq import Groq
from .config import ROOT

VOICE = ROOT / "voices" / "en_US-lessac-medium.onnx"

def transcribe(audio: bytes) -> str:
    return Groq().audio.transcriptions.create(
        file=("question.wav", audio), model="whisper-large-v3-turbo", language="en").text

@lru_cache
def _voice():
    from piper_tts import PiperVoice
    return PiperVoice.load(str(VOICE))

def speak(text: str) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        _voice().synthesize_wav(text.replace("*", ""), wav)
    return buf.getvalue()
