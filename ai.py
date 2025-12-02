"""Google Gemini AI Integration Module.

This module provides a simple demonstration of integrating Google's Gemini AI
into the Smart Systems project. It shows how to make API calls to Gemini,
handle errors, and process responses.

Environment Variables:
    GOOGLE_API_KEY: Your Google AI Studio API key for Gemini access

Example:
    To run this script:
        $ python ai.py
        
    This will send a test prompt to Gemini and print the response.

Note:
    This is a standalone test script. Future integration should connect this
    with the Telegram bot in main.py to provide AI-powered responses.
"""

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


async def get_gemini_response(user_text: str) -> str:
    if not client:
        return "Gemini AI client is not initialized."   
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=user_text,
    )
        return response.text
    except genai_errors.ClientError as err:
        # Handle API errors from Google GenAI
        # Extract status code from the error object (different versions may use different attributes)
        status_code = getattr(err, "code", None) or getattr(err, "status_code", None)

        # Check for rate limiting (HTTP 429) - common when exceeding free tier limits
        if status_code == 429:
            print(
                "Google GenAI request was rate limited or out of quota. "
                "Please review your plan and try again later."
            )
        else:
            # Handle other types of errors (network issues, invalid requests, etc.)
            print(f"Google GenAI request failed: {err}")
    else:
        # If no exception occurred, print the AI's response
        # The 'else' block only executes if the try block succeeds
        print(response.text)
    