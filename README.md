# Auto-Caption Backend

A fast and efficient FastAPI backend for automatically generating WebVTT (`.vtt`) captions for uploaded videos using OpenAI's Whisper model.

## Features

- **Video Upload**: Accepts video files via multipart upload.
- **Audio Extraction**: Uses `ffmpeg` to extract audio from videos.
- **Transcription**: Uses OpenAI's Whisper (`base` model) to accurately transcribe speech to text.
- **Caption Generation**: Automatically generates synchronized WebVTT (`.vtt`) subtitle files.
- **File Serving**: Provides endpoints to serve both the original video and the generated subtitle file.

## Prerequisites

Before running the application, make sure you have the following installed:

- **Python 3.8+**
- **FFmpeg**: Required for audio extraction from video files.
  - **macOS**: `brew install ffmpeg`
  - **Linux (Ubuntu/Debian)**: `sudo apt update && sudo apt install ffmpeg`
  - **Windows**: Download from the [official site](https://ffmpeg.org/download.html) and add it to your system PATH.

## Installation

1. **Navigate to the project directory**:
   ```bash
   cd auto-caption-backend
   ```

2. **Create a virtual environment (Optional but recommended)**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the FastAPI server**:
   Use `uvicorn` to start the application:
   ```bash
   uvicorn main:app --reload
   ```
   The server will start at `http://localhost:8000`.

2. **Access the API Documentation**:
   FastAPI automatically generates interactive API documentation which you can use to test the endpoints.
   - **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
   - **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## API Endpoints

### 1. Upload and Process Video
- **Endpoint**: `POST /api/upload-video`
- **Description**: Uploads a video file, extracts audio, transcribes it, and generates a `.vtt` file.
- **Payload**: `multipart/form-data` with a file field named `file`.
- **Response**:
  ```json
  {
      "status": "success",
      "video_url": "http://localhost:8000/api/video/video_{uuid}.mp4",
      "vtt_url": "http://localhost:8000/api/video/captions_{uuid}.vtt"
  }
  ```

### 2. Retrieve Video or Subtitle File
- **Endpoint**: `GET /api/video/{filename}`
- **Description**: Serves the stored video or generated subtitle (`.vtt`) file.

## Directories

When the app runs, it automatically creates the following directories:
- `temp_uploads/`: Temporary directory for handling file processing.
- `processed_videos/`: Directory where uploaded videos and generated `.vtt` files are stored and served from.
