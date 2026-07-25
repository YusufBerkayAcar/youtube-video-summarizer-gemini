# 🎥 YouTube AI Summarizer

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![HTML5/CSS3](https://img.shields.io/badge/Frontend-HTML5%20%2F%20CSS3%20%2F%20JS-E34F26.svg)](https://developer.mozilla.org/)
[![Google Gemini](https://img.shields.io/badge/AI-Google%20Gemini-8E44AD.svg)](https://ai.google.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A high-performance, full-featured web application that transcribes and summarizes YouTube videos using **OpenAI Whisper** and **Google Gemini AI**. Built with a custom, ultra-responsive **HTML5/CSS3/JavaScript Dark Glassmorphism SPA** frontend and a **FastAPI** REST backend.

---

## 🌟 Key Features

- **🎨 Modern Custom Web Interface:** Built from scratch using Vanilla HTML5, CSS3, and ES6 JavaScript (No Streamlit overhead!).
- **🎧 YouTube Audio Extraction:** Seamless audio downloading using `yt-dlp`.
- **📝 Automated Speech-to-Text:** Local transcription via `OpenAI Whisper` with support for multi-language auto-detection.
- **🤖 Smart AI Summarization:** Generates structured video summaries using Google Gemini models (`gemini-3.5-flash-lite`, `gemini-2.5-flash`, etc.).
- **⚙️ Customization Settings Drawer:**
  - Dynamic Gemini model selection
  - Adjustable Whisper model size (`tiny`, `base`, `small`, `medium`)
  - Target output language selection (Turkish, English, Spanish, etc.)
  - Multiple summary styles (Detailed, Executive, Key Takeaways)
- **📥 One-Click Export & Copy:** Download generated summaries (.md) and full transcripts (.txt) or copy to clipboard.
- **🔒 Secure API Key Management:** Environment-variable-first approach using `.env`.

---

## 🛠️ Architecture Workflow

```mermaid
flowchart TD
    A[User Inputs YouTube URL in Web App] --> B[Fetch Video Metadata & Thumbnail via REST API]
    B --> C[FastAPI Server Triggers Audio Download via yt-dlp]
    C --> D[Extract Audio with FFmpeg]
    D --> E[Speech-to-Text Transcription via OpenAI Whisper]
    E --> F[Generate Executive Summary via Google Gemini API]
    F --> G[Render Interactive Markdown Summary & Export Controls]
```

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/YusufBerkayAcar/youtube-video-summarizer-gemini.git
cd youtube-video-summarizer-gemini
```

### 2. Set Up Virtual Environment & Install Dependencies

```bash
python -m venv .venv
# On Windows:
.\.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure API Key

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Set your Gemini API key in `.env`:

```env
GOOGLE_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

### 4. Run the Application

```bash
python main.py
```

Open your browser and navigate to: **`http://localhost:8000`**

---

## 📂 Project Structure

```
├── static/
│   ├── index.html        # HTML5 Single-Page Application interface
│   ├── style.css         # Dark Glassmorphism CSS design system
│   └── app.js            # ES6 JavaScript logic & API handlers
├── services/
│   ├── __init__.py
│   ├── youtube.py        # Video info extraction & audio downloading
│   ├── transcriber.py    # OpenAI Whisper speech-to-text integration
│   └── summarizer.py     # Gemini AI prompt templates & API calls
├── app.py                # FastAPI REST API backend & static file server
├── config.py             # Environment & configuration management
├── utils.py              # FFmpeg resolution & file helpers
├── main.py               # Application entry point (Uvicorn server)
├── test.py               # Diagnostic & system check script
├── .env.example          # Environment variable template
├── .gitignore            # Git exclusion rules
└── requirements.txt      # Python dependencies
```

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

## 📄 License

Distributed under the MIT License.