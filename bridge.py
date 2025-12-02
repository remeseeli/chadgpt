import logging
from ai import get_gemini_response


#This is a switch for the bridge, so that we can enable or disable Gemini responses.
ENABLE_GEMINI = True

async def get_reply(user_message: str) -> str:
    """Get a reply for the user's message, optionally using Gemini AI.

    This function checks if Gemini integration is enabled. If so, it
    retrieves a response from Gemini AI. Otherwise, it returns a default
    message indicating that Gemini is disabled.

    Args:
        user_message (str): The message sent by the user.

    Returns:
        str: The reply to be sent back to the user.
    """
    if ENABLE_GEMINI:
        logging.info("Fetching response from Gemini AI.")
        try:
            gemini_response = await get_gemini_response(user_message)
            return gemini_response
        except Exception as e:
            logging.error(f"Error fetching Gemini response: {e}")
            return "Sorry, I couldn't get a response from Gemini at the moment."
    else:
        logging.info("Gemini integration is disabled.")
        return "Gemini AI responses are currently disabled."