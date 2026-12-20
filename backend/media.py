import json, subprocess
from pathlib import Path


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])


def extract_audio(video, out_wav):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(out_wav)],
                   check=True)
    return out_wav


def extract_frame(video, t, out_jpg, width=768):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(t,0):.2f}", "-i", str(video), "-frames:v", "1",
                    "-vf", f"scale='min({width},iw)':-2", "-q:v", "4", str(out_jpg)], check=True)
    return Path(out_jpg).exists()


def has_audio(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout
    return bool(out.strip())
