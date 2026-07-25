import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import config
from utils import get_ffmpeg_path, clean_file, format_duration
from services.youtube import get_video_info, download_audio, fetch_youtube_transcript
from services.transcriber import transcribe_audio
from services.summarizer import generate_summary

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=config.APP_TITLE,
    description="FastAPI Backend for YouTube AI Video Summarizer",
    version="2.0.0"
)

# Mount static directory for CSS, JS, HTML
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)

app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Models
class VideoInfoRequest(BaseModel):
    url: str = Field(..., example="https://www.youtube.com/watch?v=dQw4w9WgXcQ")

class SummarizeRequest(BaseModel):
    url: str
    gemini_model: str = config.DEFAULT_GEMINI_MODEL
    whisper_model: str = config.DEFAULT_WHISPER_MODEL
    target_language: str = "Turkish"
    summary_style: str = "Detailed Summary"
    api_key: str | None = None

# Routes
@app.get("/")
def read_root():
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "API Server Running. Frontend static/index.html not found."}

@app.get("/api/config")
def get_config():
    ffmpeg_path = get_ffmpeg_path()
    return {
        "api_key_configured": bool(config.GOOGLE_API_KEY),
        "api_key": config.GOOGLE_API_KEY,
        "default_gemini_model": config.DEFAULT_GEMINI_MODEL,
        "available_gemini_models": config.AVAILABLE_GEMINI_MODELS,
        "default_whisper_model": config.DEFAULT_WHISPER_MODEL,
        "available_whisper_models": config.AVAILABLE_WHISPER_MODELS,
        "ffmpeg_path": ffmpeg_path,
        "ffmpeg_ready": bool(ffmpeg_path),
        "app_title": config.APP_TITLE,
    }

@app.post("/api/video-info")
def fetch_video_info(req: VideoInfoRequest):
    if not req.url:
        raise HTTPException(status_code=400, detail="YouTube URL is required.")
    info = get_video_info(req.url)
    if not info:
        raise HTTPException(status_code=404, detail="Could not extract video metadata from URL.")
    info["formatted_duration"] = format_duration(info.get("duration", 0))
    return info

@app.post("/api/summarize")
def summarize_video(req: SummarizeRequest):
    if not req.url:
        raise HTTPException(status_code=400, detail="YouTube URL is required.")
    
    api_key = req.api_key or config.GOOGLE_API_KEY
    if not api_key:
        raise HTTPException(status_code=400, detail="Gemini API Key is missing. Please provide it in settings.")

    audio_file = None
    transcript_text = None
    detected_lang = "auto"
    used_method = "youtube_captions"

    try:
        # Step 1: Try instant YouTube transcript API (<1 second, zero bandwidth!)
        logger.info(f"Attempting instant transcript fetch for {req.url}")
        transcript_text = fetch_youtube_transcript(req.url)

        if transcript_text:
            logger.info("✓ Instant YouTube transcript retrieved successfully!")
        else:
            # Step 2: Fallback to fast lightweight audio download & Whisper transcription
            logger.info("Direct transcript unavailable, falling back to fast audio download & Whisper...")
            ffmpeg_path = get_ffmpeg_path()
            if not ffmpeg_path:
                raise HTTPException(status_code=500, detail="FFmpeg not found on server. Please check setup.")

            audio_file = download_audio(req.url)
            transcription = transcribe_audio(
                audio_path=audio_file,
                model_name=req.whisper_model,
                language=None if req.target_language == "Same as Video" else None
            )
            transcript_text = transcription.get("text", "")
            detected_lang = transcription.get("language", "unknown")
            used_method = f"whisper_{req.whisper_model}"

        if not transcript_text:
            raise HTTPException(status_code=422, detail="Failed to retrieve or generate transcript for this video.")

        # Step 3: Summarize with Gemini
        logger.info(f"Summarizing with Gemini ({req.gemini_model})")
        output_lang = detected_lang if req.target_language == "Same as Video" else req.target_language
        summary_md = generate_summary(
            transcript_text=transcript_text,
            api_key=api_key,
            model_name=req.gemini_model,
            summary_style=req.summary_style,
            target_language=output_lang
        )

        return {
            "success": True,
            "summary": summary_md,
            "transcript": transcript_text,
            "detected_language": detected_lang,
            "gemini_model": req.gemini_model,
            "whisper_model": req.whisper_model,
            "method": used_method
        }

    except Exception as e:
        logger.error(f"Summarization error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if audio_file:
            clean_file(audio_file)
