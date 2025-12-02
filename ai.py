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

# Load environment variables from .env file
# This must be done before accessing any environment variables
load_dotenv()

# Retrieve the Google API key from environment variables
# This key is obtained from Google AI Studio (https://aistudio.google.com/)
api_key = os.getenv("GOOGLE_API_KEY")

# Validate that the API key exists - fail fast if not configured
if not api_key:
    raise RuntimeError(
        "GOOGLE_API_KEY is not set. Please add it to your environment or .env file."
    )

# Initialize the Gemini client with the API key
# This client is used to make all API requests to Google's Gemini models
client = genai.Client(api_key=api_key)

# Attempt to generate content using Gemini AI
# This is wrapped in try-except-else to handle various error scenarios
try:
    # Call the Gemini API with:
    # - model: "gemini-2.5-flash-lite" (fast, lightweight model for quick responses)
    # - contents: The prompt/question to send to the AI
    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents="Explain how AI works in a few words",
    )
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
    