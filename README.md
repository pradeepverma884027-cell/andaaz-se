# Andaaz Se

Turns informal Hindi / Hinglish / English home-cooking videos into structured recipes. Keeps the cook's own
words ("thoda sa ghee") next to an amount (~1–2 tbsp), with clickable timestamps and video frames.

**Runs fully on your computer. No AWS, no API keys, no cloud.**

## How it works
1. **Upload** a video (MP4 / MOV / WebM, max 5 min / 100 MB).
2. **Whisper** (`faster-whisper`, local, CPU) turns speech into timed text. Handles Hindi + English.
3. **Cue detection** (`backend/cues.py`): vague words in Devanagari and romanized Hindi (थोड़ा/thoda, इतना/itna, chutki, jab tak rang badle…).
4. **Frames** (FFmpeg): 2 frames at each vague moment, plus one per step.
5. **Recipe compiler** (`backend/compiler.py`, `backend/lexicon.py`): rule engine that finds ingredients, amounts
   ("do cup paani" → 2 cups water), vague amounts → typical kitchen amounts, actions, times, "until…" conditions,
   pressure-cooker whistles and safety notes.
   *Optional:* if [Ollama](https://ollama.com) is installed with a vision model, set `OLLAMA_MODEL` and it reads the frames too.
6. **Recipe card UI**: video + steps side by side, badges (Spoken / Typical estimate), Markdown / PDF export.

## Run on Windows (PowerShell)
Needs Python 3.10+ and FFmpeg (`winget install Gyan.FFmpeg`, then reopen PowerShell).
```powershell
cd andaaz-se
python -m venv .venv
Set-ExecutionPolicy -Scope Process Bypass; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python backend\warmup.py        # one time: downloads the Whisper model (~480 MB)
cd backend; uvicorn app:app --port 8000
```
Open http://localhost:8000.

## Run on Mac / Linux
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python backend/warmup.py
cd backend && uvicorn app:app --port 8000
```

## Options
- Faster but weaker Hindi: `$env:WHISPER_MODEL="base"` (PowerShell) before starting.
- Force Hindi: `$env:WHISPER_LANG="hi"`.
- Safe pitch fallback (prepared sample recipe): `$env:DEMO="1"`.

## Limits
- Vague amounts are *typical* home-kitchen amounts for the phrase, not measured from the video. They are
  labelled "Typical estimate". With `OLLAMA_MODEL` set, a local vision model can estimate from frames instead.
- The visual note under each step is the main colour seen in the frame (e.g. "golden yellow → brown").
