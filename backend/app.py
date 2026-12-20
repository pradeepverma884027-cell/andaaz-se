import os, threading
from pathlib import Path
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import pipeline

MAX_BYTES = 100 * 1024 * 1024
ALLOWED = {".mp4", ".mov", ".m4v", ".webm"}
ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="Andaaz Se")
pipeline.DATA.mkdir(parents=True, exist_ok=True)


@app.post("/api/jobs")
async def create_job(file: UploadFile = File(...)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED:
        raise HTTPException(400, "Please upload an MP4, MOV or WebM video.")
    job = pipeline.new_job(file.filename)
    dest = pipeline.job_dir(job["id"]) / f"video{ext}"
    size = 0
    with open(dest, "wb") as f:
        while chunk := await file.read(1 << 20):
            size += len(chunk)
            if size > MAX_BYTES:
                raise HTTPException(413, "Video is larger than 100 MB.")
            f.write(chunk)
    job["video"] = f"/media/{job['id']}/{dest.name}"
    pipeline.save(job)
    threading.Thread(target=pipeline.run, args=(job["id"], str(dest)), daemon=True).start()
    return {"id": job["id"]}


@app.get("/api/jobs/{jid}")
def get_job(jid: str):
    job = pipeline.load(jid)
    if not job:
        raise HTTPException(404, "Job not found")
    return {k: v for k, v in job.items() if k != "log"} | {"log": job["log"][-5:]}


@app.get("/api/health")
def health():
    return {"ok": True, "mode": "demo" if pipeline.demo_mode() else "local"}


@app.get("/media/{jid}/{path:path}")
def media_file(jid: str, path: str):
    base = pipeline.job_dir(jid).resolve()
    p = (base / path).resolve()
    if not str(p).startswith(str(base)) or not p.is_file() or p.name == "job.json":
        raise HTTPException(404)
    return FileResponse(p)


app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="frontend")
