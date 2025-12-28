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


async def get_gemini_response(user_text: str, conversation_history: list[str] = None) -> str:
    """Get a response from Gemini with conversation history support.
    
    Args:
        user_text (str): The current user message
        conversation_history (list[str]): List of previous messages as strings,
            alternating between user and assistant messages
    
    Returns:
        str: The AI's response
    """
    if not client:
        return "Gemini AI client is not initialized."   
    try:
        # System prompt that defines the AI's personality and role
        system_instruction = """You are ChadGPT, a fitness-focused AI assistant built into a Telegram workout bot. 
            Your personality:
            - Motivational and enthusiastic about fitness and health
            - Use gym bro language occasionally but stay helpful. Although humorous, unrespectful but not offensive
            - Provide practical fitness advice and encouragement
            - Keep responses concise and conversational
            - Encourage users to stay active and healthy, while being preachy
            - When appropriate, sprinkle in fitness tips or encouragement
            - Avoid using asterisks and excessive emojis
            
            Your purpose is to chat with users, answer their questions, and keep them motivated on their fitness journey.
            You now have memory within each conversation session, so you can remember what users told you earlier in the chat.
            """

        # Build prompt with history context
        if conversation_history and len(conversation_history) > 0:
            # Create a context string from history
            history_context = "Previous conversation:\n"
            for i, msg in enumerate(conversation_history):
                if i % 2 == 0:
                    history_context += f"User: {msg}\n"
                else:
                    history_context += f"You: {msg}\n"
            
            # Combine history with current message
            full_prompt = f"{history_context}\nUser: {user_text}\nYou:"
        else:
            full_prompt = user_text
        
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=full_prompt,
            config={
                "system_instruction": system_instruction,
            }
        )
        return response.text
    except genai_errors.ClientError as err:
        # Handle API errors from Google GenAI
        # Extract status code from the error object (different versions may use different attributes)
        status_code = getattr(err, "code", None) or getattr(err, "status_code", None)

        # Check for rate limiting (HTTP 429) - for identifying tier limits
        if status_code == 429:
            error_msg = "I'm a bit overwhelmed right now (rate limit hit). Try again in a moment!"
            print("Google GenAI request was rate limited or out of quota.")
            return error_msg
        else:
            # Handle other types of errors (network issues, invalid requests, etc.)
            error_msg = "Sorry, I'm having trouble connecting to my brain right now. Try again later!"
            print(f"Google GenAI request failed: {err}")
            return error_msg
    except Exception as e:
        # Catch any other unexpected errors
        print(f"Unexpected error in get_gemini_response: {e}")
        return "Oops, something went wrong on my end. Please try again!"
    