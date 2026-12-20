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


def transcribe(audio_path):
    """Returns (segments, language). segments: [{start, end, text}]"""
    lang = os.environ.get("WHISPER_LANG") or None  # e.g. "hi" to force Hindi
    segs, info = get_model().transcribe(str(audio_path), language=lang, vad_filter=True,
                                         initial_prompt=PROMPT, beam_size=5)
    out = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()} for s in segs if s.text.strip()]
    return out, info.language
