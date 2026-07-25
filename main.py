import uvicorn
import logging

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Starting YouTube AI Summarizer Web Application")
    print("🌐 Open in browser: http://localhost:8000")
    print("=" * 60)
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
