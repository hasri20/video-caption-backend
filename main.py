import os
import shutil
import uuid
import subprocess
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import whisper

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "temp_uploads"
PROCESSED_DIR = "processed_videos"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

print("Loading Whisper model...")
model = whisper.load_model("base")
print("Whisper model loaded!")

def generate_vtt(result, vtt_path):
    with open(vtt_path, "w", encoding="utf-8") as vtt_file:
        vtt_file.write("WEBVTT\n\n")
        for i, segment in enumerate(result["segments"], start=1):
            start = format_timestamp_vtt(segment["start"])
            end = format_timestamp_vtt(segment["end"])
            text = segment["text"].strip().replace('-->', '->')
            vtt_file.write(f"{i}\n{start} --> {end}\n{text}\n\n")

def format_timestamp_vtt(seconds: float):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"

def process_video(video_path: str, vtt_path: str):
    print(f"Extracting audio from {video_path}")
    audio_path = video_path.rsplit('.', 1)[0] + ".wav"
    subprocess.run(["ffmpeg", "-i", video_path, "-q:a", "0", "-map", "a", audio_path, "-y"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("Transcribing audio...")
    result = model.transcribe(audio_path)
    
    print("Generating VTT file...")
    generate_vtt(result, vtt_path)
    
    print("Process complete!")

    if os.path.exists(audio_path):
        os.remove(audio_path)

@app.post("/api/upload-video")
async def upload_video(file: UploadFile = File(...)):
    job_id = str(uuid.uuid4())
    ext = os.path.splitext(file.filename)[1]
    if not ext:
        ext = ".mp4"
        
    # We will just keep the original video in processed_videos to serve it
    video_filename = f"video_{job_id}{ext}"
    video_path = os.path.join(PROCESSED_DIR, video_filename)
    
    vtt_filename = f"captions_{job_id}.vtt"
    vtt_path = os.path.join(PROCESSED_DIR, vtt_filename)
    
    # Save the uploaded file directly to processed_videos since we aren't re-encoding it
    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        process_video(video_path, vtt_path)
        return {
            "status": "success", 
            "video_url": f"http://localhost:8000/api/video/{video_filename}",
            "vtt_url": f"http://localhost:8000/api/video/{vtt_filename}"
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/video/{filename}")
async def get_video(filename: str):
    file_path = os.path.join(PROCESSED_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path)
    return {"status": "error", "message": "File not found"}
