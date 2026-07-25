import google.generativeai as genai

PROMPT_TEMPLATES = {
    "Detailed Summary": """
You are an expert video assistant. Analyze the YouTube transcript and produce a detailed, highly structured summary in {language}:

# 🎥 Video Overview

**📌 Main Topic:**
(Clear 1-2 sentence description)

**💡 Detailed Key Points:**
- Point 1
- Point 2
- Point 3

**🎯 Key Takeaways & Conclusion:**
(Actionable takeaways and summary ending)

--- TRANSCRIPT ---
{transcript}
""",
    "Executive Summary": """
Provide a concise executive summary in {language} for a busy professional:

# 📊 Executive Summary

- **Core Message:** (Single bullet point)
- **Top 3 Insights:**
  1. ...
  2. ...
  3. ...
- **Action Items / Next Steps:** (If applicable)

--- TRANSCRIPT ---
{transcript}
""",
    "Key Takeaways & Bullet Points": """
Summarize the key points in clean bullet points in {language}:

# 📌 Key Takeaways

- Key Point 1
- Key Point 2
- Key Point 3
- Key Point 4

--- TRANSCRIPT ---
{transcript}
"""
}

def generate_summary(
    transcript_text: str,
    api_key: str,
    model_name: str = "gemini-3.5-flash-lite",
    summary_style: str = "Detailed Summary",
    target_language: str = "Turkish"
) -> str:
    """Configures Gemini API and generates summary for transcript text."""
    if not api_key:
        raise ValueError("Google API key is missing. Please provide it in .env or the sidebar.")

    genai.configure(api_key=api_key)

    template = PROMPT_TEMPLATES.get(summary_style, PROMPT_TEMPLATES["Detailed Summary"])
    prompt = template.format(language=target_language, transcript=transcript_text)

    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        raise RuntimeError(f"Gemini API Error ({model_name}): {e}")
