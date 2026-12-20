"""End-to-end pipeline: upload -> transcribe -> cue detection -> frame extraction -> agent -> recipe."""
import json, os, time, traceback, uuid
from pathlib import Path

import media
from cues import detect_cues
from transcript import segments_from_transcribe
import demo

DATA = Path(os.environ.get("DATA_DIR", Path(__file__).resolve().parent.parent / "data"))
MAX_FRAMES = 20
JOBS = {}


def demo_mode():
    return os.environ.get("DEMO", "0") == "1"


def job_dir(jid):
    return DATA / jid


def save(job):
    JOBS[job["id"]] = job
    (job_dir(job["id"]) / "job.json").write_text(json.dumps(job, ensure_ascii=False, indent=1))


def load(jid):
    if jid in JOBS:
        return JOBS[jid]
    p = job_dir(jid) / "job.json"
    return json.loads(p.read_text()) if p.exists() else None


def new_job(filename):
    jid = uuid.uuid4().hex[:10]
    job_dir(jid).mkdir(parents=True, exist_ok=True)
    job = {"id": jid, "filename": filename, "status": "uploaded", "stage": "Uploaded", "error": None,
           "mode": "demo" if demo_mode() else "local", "recipe": None, "video": None, "log": []}
    save(job)
    return job


def _stage(job, status, stage):
    job["status"], job["stage"] = status, stage
    job["log"].append(f"{time.strftime('%H:%M:%S')} {stage}")
    save(job)


def run(jid, video_path):
    job = load(jid)
    try:
        video = Path(video_path)
        dur = media.duration(video)
        if dur > 5 * 60 + 1:
            raise ValueError("Video is longer than 5 minutes. Please trim it and try again.")

        _stage(job, "transcribing", "Transcribing speech on this computer (Whisper)")
        if demo_mode():
            time.sleep(1.5)
            segs, lang = demo.sample_transcript(dur), "hi"
        else:
            if not media.has_audio(video):
                raise ValueError("No audio track found in this video.")
            import stt
            wav = media.extract_audio(video, job_dir(jid) / "audio.wav")
            segs, lang = stt.transcribe(wav)
            if not segs:
                raise ValueError("No speech detected in this video.")
        job["transcript"] = segs
        save(job)

        _stage(job, "analyzing", "Finding vague cues & extracting frames")
        cues = detect_cues(segs)
        frames, fdir = [], job_dir(jid) / "frames"
        fdir.mkdir(exist_ok=True)
        for c in cues:
            for suffix, off in (("a", 0.0), ("b", 2.0)):
                if len(frames) >= MAX_FRAMES:
                    break
                t = min(c["time"] + off, max(dur - 0.1, 0))
                name = f"{c['id']}_{suffix}.jpg"
                if media.extract_frame(video, t, fdir / name):
                    frames.append({"key": f"frames/{name}", "path": str(fdir / name), "time": t, "cue_id": c["id"]})
        job["cues"] = cues
        save(job)

        _stage(job, "compiling", "Compiling your recipe")
        if demo_mode():
            time.sleep(1)
            recipe = demo.demo_recipe(segs, cues, frames, dur)
        else:
            from compiler import compile_recipe, visual_state
            recipe, engine = compile_recipe(segs, cues, frames, lang, job["filename"], log=lambda m: job["log"].append(m))
            job["engine"] = engine
            # baseline frame for steps that have none
            for st in recipe["steps"]:
                if not st.get("frame_keys") and len(frames) < MAX_FRAMES:
                    name = f"step_{st['step_number']:02d}.jpg"
                    t = min(st["timestamp_sec"] + 1.0, max(dur - 0.1, 0))
                    if media.extract_frame(video, t, fdir / name):
                        f = {"key": f"frames/{name}", "path": str(fdir / name), "time": t, "cue_id": None}
                        frames.append(f)
                        st["frame_keys"] = [f["key"]]
                        if not st.get("visual_state"):
                            st["visual_state"] = visual_state([f])
        recipe["duration_sec"] = round(dur, 1)
        valid = {f["key"] for f in frames}
        for s in recipe["steps"]:
            s["frame_keys"] = [k for k in s.get("frame_keys", []) if k in valid]
        job["recipe"] = recipe
        _stage(job, "ready", "Ready")
    except Exception as e:  # noqa
        job["error"] = str(e)
        job["failed_at"] = job.get("status")
        job["log"].append(traceback.format_exc()[-800:])
        _stage(job, "failed", "Failed")
