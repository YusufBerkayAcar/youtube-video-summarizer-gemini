import functools
import whisper

@functools.lru_cache(maxsize=4)
def load_whisper_model(model_name: str = "tiny"):
    """Loads and caches the Whisper speech recognition model in memory."""
    try:
        return whisper.load_model(model_name)
    except Exception as e:
        raise RuntimeError(f"Failed to load Whisper model '{model_name}': {e}")

def transcribe_audio(audio_path: str, model_name: str = "tiny", language: str | None = None) -> dict:
    """
    Transcribes audio file using OpenAI Whisper.
    Returns dict containing text and detected language.
    """
    model = load_whisper_model(model_name)
    
    kwargs = {}
    if language and language.lower() != "auto":
        kwargs["language"] = language

    result = model.transcribe(audio_path, **kwargs)
    return {
        "text": result.get("text", "").strip(),
        "language": result.get("language", "unknown")
    }
