"""Run once before the demo: downloads + loads the Whisper model so the first upload is fast."""
import time, stt
t = time.time(); stt.get_model(); print(f"Whisper model ready in {time.time()-t:.0f}s")
