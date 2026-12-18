import uuid, json, shutil, os
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from .config import UPLOAD_DIR, CLIP_DIR
from .db import init_db, save_job, update_job, get_jobs
from .processor import process_video
from .metadata import generate_metadata
from .youtube import oauth_configured, get_authorization_url

app = FastAPI(title="THRAX AI CLIPPER")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/", response_class=HTMLResponse)
def home():
    return Path("app/static/index.html").read_text(encoding="utf-8")

def run_job(job_id, path, game):
    try:
        update_job(job_id,"processing","Analysing video and creating clips...")
        result = process_video(path, game)
        update_job(job_id,"completed","Processing finished. Review detected events.",json.dumps(result))
    except Exception as e:
        update_job(job_id,"failed",str(e)[:500])

@app.post("/api/upload")
async def upload(background: BackgroundTasks, video: UploadFile=File(...),
                 game: str=Form(...)):
    allowed = {"GTA V","BGMI","Free Fire","Valorant"}
    if game not in allowed:
        raise HTTPException(400,"Unsupported game")
    ext = Path(video.filename or "").suffix.lower()
    if ext not in {".mp4",".mov",".mkv",".webm"}:
        raise HTTPException(400,"Upload MP4, MOV, MKV or WEBM")
    job_id = uuid.uuid4().hex[:12]
    path = UPLOAD_DIR / f"{job_id}{ext}"
    size=0
    with path.open("wb") as f:
        while chunk := await video.read(1024*1024):
            size += len(chunk)
            if size > 1024*1024*1024:
                path.unlink(missing_ok=True)
                raise HTTPException(413,"Maximum upload size is 1 GB")
            f.write(chunk)
    save_job(job_id, video.filename, game, "queued", "Waiting for processor")
    background.add_task(run_job, job_id, str(path), game)
    return {"job_id":job_id,"status":"queued"}

@app.get("/api/jobs")
def jobs():
    out=[]
    for j in get_jobs():
        try: j["result"]=json.loads(j.pop("result_json") or "{}")
        except: j["result"]={}
        out.append(j)
    return out

@app.get("/api/clips/{filename}")
def clip(filename: str):
    path = (CLIP_DIR / filename).resolve()
    if path.parent != CLIP_DIR.resolve() or not path.exists():
        raise HTTPException(404,"Clip not found")
    return FileResponse(path, media_type="video/mp4", filename=filename)

@app.get("/api/metadata")
def metadata(game: str, events: str="gameplay highlight", language: str="English"):
    return generate_metadata(game, [x.strip() for x in events.split(",") if x.strip()], language)

@app.get("/api/youtube/status")
def youtube_status():
    return {"configured":oauth_configured(),
            "message":"OAuth credentials configured" if oauth_configured()
            else "Google Cloud OAuth credentials are still required."}

@app.get("/api/youtube/connect")
def youtube_connect():
    try:
        return RedirectResponse(get_authorization_url())
    except Exception as e:
        raise HTTPException(400,str(e))
