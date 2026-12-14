from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from extract import extract
from pydantic import BaseModel

import db
from job_card import Job, JobStatus

app = FastAPI(title="Quote Intake Agent")
app.mount("/static", StaticFiles(directory="static"), name="static")
db.init_db()
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_PHOTOS = 5
MAX_PHOTO_BYTES = 5 * 1024 * 1024  # 5 MB

@app.get("/")
def index():
    return FileResponse("static/index.html")

@app.get("/api/health")
def health():
    return {"ok": True}


@app.post("/api/intake", response_model=Job)
def intake(
    message: str = Form(...),
    customer_name: str = Form(""),
    customer_email: str = Form(""),
    customer_phone: str = Form(""),
    photos: list[UploadFile] = File(default=[]),
):
    message = message.strip()
    if not message:
        raise HTTPException(400, "Message is required")

    photos = [p for p in photos if p.filename]
    if len(photos) > MAX_PHOTOS:
        raise HTTPException(400, f"Maximum {MAX_PHOTOS} photos")

    images = []
    for photo in photos:
        if photo.content_type not in ALLOWED_TYPES:
            raise HTTPException(400, f"{photo.filename}: only JPEG, PNG, WebP or GIF allowed")
        data = photo.file.read()
        if len(data) > MAX_PHOTO_BYTES:
            raise HTTPException(400, f"{photo.filename}: larger than 5 MB")
        images.append((photo.content_type, data))

    try:
        card = extract(message, images)
    except Exception as e:
        print(f"[intake] failed: {e}")
        raise HTTPException(502, "The AI agent couldn't process this enquiry. Please try again.")

    return db.save_job(customer_name, customer_email, customer_phone, card)

@app.get("/api/jobs", response_model=list[Job])
def jobs():
    return db.list_jobs()


class StatusUpdate(BaseModel):
    status: JobStatus


@app.patch("/api/jobs/{job_id}/status", response_model=Job)
def set_status(job_id: int, body: StatusUpdate):
    job = db.update_status(job_id, body.status)
    if job is None:
        raise HTTPException(404, "Job not found")
    return job


@app.get("/dashboard")
def dashboard():
    return FileResponse("static/dashboard.html")