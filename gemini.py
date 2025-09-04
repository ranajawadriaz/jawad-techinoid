# gemini.py
from google import genai
from google.genai import types
from config import api

# Initialize Gemini client
client = genai.Client(api_key=api)
model = "gemini-2.5-flash"

def humanize_text(original_text: str, prompt: str) -> str:
    """
    Sends text + user editing instructions to Gemini and returns the humanized text.
    """
    full_prompt = f"""
You are an advanced document editor. 
Here is the original text:
---
{original_text}
---

User's editing instructions:
{prompt}

Your task:
1. Rewrite or edit the text exactly as per instructions.
2. Ensure the wording is natural, human-like, and undetectable by AI detectors.
3. Keep the meaning intact.
"""

    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=full_prompt)],
        ),
    ]

    generate_content_config = types.GenerateContentConfig(
        response_mime_type="text/plain"
    )

    try:
        response = ""
        for chunk in client.models.generate_content_stream(
            model=model,
            contents=contents,
            config=generate_content_config,
        ):
            response += chunk.text
        return response.strip()

    except Exception as e:
        return f"Error calling Gemini: {str(e)}"
