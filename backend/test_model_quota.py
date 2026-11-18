import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

candidates = [
    "gemini-flash-latest",
    "gemini-flash-lite-latest",
    "gemini-2.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite"
]

for m in candidates:
    try:
        response = client.models.generate_content(
            model=m,
            contents="Say 'OK' in 1 word"
        )
        print(f"MODEL {m}: SUCCESS -> {response.text.strip()}")
    except Exception as e:
        print(f"MODEL {m}: ERROR -> {e}")
