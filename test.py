"""
YouTube Video Summarizer - Diagnostic Test Script
Run this script to verify your environment setup, API keys, and system dependencies.
"""

import sys
import config
from utils import get_ffmpeg_path
import google.generativeai as genai

# Ensure UTF-8 output on Windows terminal
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass


def run_diagnostics():
    print("=" * 50)
    print("🔍 YOUTUBE AI SUMMARIZER DIAGNOSTICS")
    print("=" * 50)

    # 1. API Key Check
    print("\n1. Checking API Key Configuration...")
    api_key = config.GOOGLE_API_KEY
    if not api_key:
        print("   ❌ GOOGLE_API_KEY is not configured in .env file or environment.")
    else:
        masked_key = api_key[:6] + "..." + api_key[-4:] if len(api_key) > 10 else "***"
        print(f"   ✓ API Key found: {masked_key}")

    # 2. FFmpeg Check
    print("\n2. Checking FFmpeg Installation...")
    ffmpeg_path = get_ffmpeg_path()
    if ffmpeg_path:
        print(f"   ✓ FFmpeg detected at: {ffmpeg_path}")
    else:
        print("   ❌ FFmpeg NOT found! Please add ffmpeg.exe to project root or install it in system PATH.")

    # 3. Whisper Import Check
    print("\n3. Checking OpenAI Whisper Import...")
    try:
        import whisper
        print("   ✓ OpenAI Whisper is installed.")
    except ImportError as e:
        print(f"   ❌ Failed to import whisper: {e}")

    # 4. Gemini API Connectivity Check
    print("\n4. Checking Gemini API Models...")
    if api_key:
        try:
            genai.configure(api_key=api_key)
            models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
            print(f"   ✓ Successfully connected! Found {len(models)} accessible models.")
            for m in models[:5]:
                print(f"     - {m}")
            if len(models) > 5:
                print(f"     ... and {len(models) - 5} more.")
        except Exception as e:
            print(f"   ❌ Gemini API Error: {e}")
    else:
        print("   ⚠️ Skipped Gemini model listing (missing API key).")

    print("\n" + "=" * 50)
    print("Diagnostic Complete.")
    print("=" * 50)

if __name__ == "__main__":
    run_diagnostics()