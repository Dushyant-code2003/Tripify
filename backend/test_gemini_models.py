import os
import asyncio
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

for m in ["gemini-3.6-flash", "gemini-3.6-pro", "gemini-3.0-flash"]:
    try:
        response = client.models.generate_content(
            model=m,
            contents="Say hello in 5 words"
        )
        print(f"Model {m}: SUCCESS -> {response.text}")
    except Exception as e:
        print(f"Model {m}: FAILED -> {e}")
