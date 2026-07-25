import os
import re
import uuid
import logging
import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi
from utils import get_ffmpeg_path

logger = logging.getLogger(__name__)

def extract_video_id(url: str) -> str | None:
    """Extracts 11-character YouTube video ID from various URL formats."""
    match = re.search(r"(?:v=|\/|be\/|embed\/)([a-zA-Z0-9_-]{11})", url)
    return match.group(1) if match else None

def get_video_info(url: str) -> dict | None:
    """Fetches video metadata (title, author, duration, thumbnail) without downloading."""
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                "title": info.get("title", "YouTube Video"),
                "author": info.get("uploader", "Unknown Channel"),
                "duration": info.get("duration", 0),
                "thumbnail": info.get("thumbnail", ""),
                "view_count": info.get("view_count", 0),
            }
    except Exception as e:
        logger.error(f"Error fetching video info: {e}")
        return None

def fetch_youtube_transcript(url: str) -> str | None:
    """
    Attempts to fetch existing YouTube captions/subtitles directly via API.
    Returns transcript text instantly (in <1 sec) without downloading audio file.
    """
    video_id = extract_video_id(url)
    if not video_id:
        return None

    try:
        api = YouTubeTranscriptApi()
        # 1. Try to fetch direct transcript (Turkish, English, etc.)
        try:
            fetched = api.fetch(video_id)
            if fetched:
                return " ".join([item.text for item in fetched])
        except Exception:
            pass

        # 2. Try listing available transcripts and finding Turkish or English
        transcript_list = api.list(video_id)
        
        # Try manual subtitles first, then auto-generated
        try:
            t = transcript_list.find_transcript(['tr', 'en'])
            fetched = t.fetch()
            return " ".join([item.text for item in fetched])
        except Exception:
            pass

        try:
            t = transcript_list.find_generated_transcript(['tr', 'en'])
            fetched = t.fetch()
            return " ".join([item.text for item in fetched])
        except Exception:
            # Fallback to any first available transcript
            for t in transcript_list:
                fetched = t.fetch()
                return " ".join([item.text for item in fetched])

    except Exception as e:
        logger.info(f"Direct transcript fetch unavailable for {video_id}: {e}")
        return None

def download_audio(url: str) -> str:
    """
    Fast, bandwidth-optimized audio downloader using yt_dlp.
    Selects low-bitrate m4a/audio streams (~5-15MB) and converts quickly.
    """
    ffmpeg_path = get_ffmpeg_path()
    if not ffmpeg_path:
        raise RuntimeError("FFmpeg executable not found. Please install FFmpeg or place ffmpeg.exe in project root.")

    output_filename = f"audio_{uuid.uuid4().hex[:8]}"

    ydl_opts = {
        # Select fast/lightweight audio streams (prefer m4a or low-bitrate audio)
        "format": "ba[ext=m4a]/ba[abr<=96]/ba/bestaudio",
        "ffmpeg_location": ffmpeg_path,
        "concurrent_fragment_downloads": 4,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "96", # Fast 96kbps quality (perfect for speech & 4x smaller)
        }],
        "outtmpl": output_filename,
        "quiet": True,
        "no_warnings": True
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    final_path = output_filename + ".mp3"
    if not os.path.exists(final_path):
        raise FileNotFoundError(f"Audio file failed to download: {final_path}")

    return final_path
