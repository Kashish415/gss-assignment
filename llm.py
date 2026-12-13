import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
_api_key = os.getenv("GEMINI_API_KEY", "").strip()
_client = genai.Client(api_key=_api_key) if _api_key else None

def ask_gemini(system_prompt: str, text: str, schema):
    if not _client:
        return None
    try:
        resp = _client.models.generate_content(
            model=MODEL,
            contents=text,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0,
                response_mime_type="application/json",
                response_schema=schema,
                http_options=types.HttpOptions(timeout=15000),
            ),
        )
        return schema.model_validate_json(resp.text)
    except Exception as exc:
        print("Gemini fallback:", exc)
        return None

