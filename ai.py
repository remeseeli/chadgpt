import os

from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise RuntimeError(
        "GOOGLE_API_KEY is not set. Please add it to your environment or .env file."
    )

client = genai.Client(api_key=api_key)

try:
    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents="Explain how AI works in a few words",
    )
except genai_errors.ClientError as err:
    status_code = getattr(err, "code", None) or getattr(err, "status_code", None)

    if status_code == 429:
        print(
            "Google GenAI request was rate limited or out of quota. "
            "Please review your plan and try again later."
        )
    else:
        print(f"Google GenAI request failed: {err}")
else:
    print(response.text)
    