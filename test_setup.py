"""
Quick sanity check: confirms your .env file and Gemini API key work
before we build anything real on top of it.
"""

import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key or api_key == "your_key_here":
    raise SystemExit(
        "GEMINI_API_KEY is missing or still the placeholder. "
        "Check your .env file."
    )

client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents="Say hello in exactly five words.",
)

print("API key works. Model responded:")
print(response.text)