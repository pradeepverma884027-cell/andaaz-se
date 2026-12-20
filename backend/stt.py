"""Local speech-to-text with faster-whisper. No cloud, no keys.
First run downloads the model once (small = ~480 MB) and caches it."""
import os

_model = None
PROMPT = ("Hinglish cooking video. Kadhai mein thoda sa ghee daalo, namak, haldi, mirch, jeera, "
          "pyaaz, tamatar, chammach, katori, jab tak rang badle, chalate raho, ek chutki.")


def get_model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    return _model


def load_audio(path, sr=16000):
    """Decode audio with FFmpeg into float32 mono 16 kHz.
    Avoids faster-whisper's PyAV reader, which breaks on new PyAV versions (metadata_errors error)."""
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1",
                          "-ar", str(sr), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def transcribe(audio_path):
    """Returns (segments, language). segments: [{start, end, text}]"""
    lang = os.environ.get("WHISPER_LANG") or None  # e.g. "hi" to force Hindi
    segs, info = get_model().transcribe(load_audio(audio_path), language=lang, vad_filter=True,
                                         initial_prompt=PROMPT, beam_size=5)
    out = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()} for s in segs if s.text.strip()]
    return out, info.language
