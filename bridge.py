import logging
from ai import get_gemini_response


#This is a switch for the bridge, so that we can enable or disable Gemini responses.
ENABLE_GEMINI = True

async def get_reply(user_message: str, user_id: int, conversation_histories: dict) -> str:
    """Get a reply for the user's message, optionally using Gemini AI.

    This function checks if Gemini integration is enabled. If so, it
    retrieves a response from Gemini AI with conversation history support.
    Otherwise, it returns a default message indicating that Gemini is disabled.

    Args:
        user_message (str): The message sent by the user.
        user_id (int): The unique user ID to track conversation history.
        conversation_histories (dict): Dictionary storing conversation history per user.

    Returns:
        str: The reply to be sent back to the user.
    """
    if ENABLE_GEMINI:
        logging.info(f"Fetching response from Gemini AI for user {user_id}.")
        try:
            # Get or initialize conversation history for this user
            if user_id not in conversation_histories:
                conversation_histories[user_id] = []
            
            user_history = conversation_histories[user_id]
            
            # Get response from Gemini with conversation history
            gemini_response = await get_gemini_response(user_message, user_history)
            
            # Update conversation history with the new exchange
            # Store as simple strings alternating user/assistant
            user_history.append(user_message)
            user_history.append(gemini_response)
            
            # Keep only the last 20 messages (10 exchanges) to avoid token limits
            if len(user_history) > 20:
                user_history = user_history[-20:]
                conversation_histories[user_id] = user_history
            
            return gemini_response
        except Exception as e:
            logging.error(f"Error fetching Gemini response: {e}")
            return "Sorry, I couldn't get a response from Gemini at the moment."
    else:
        logging.info("Gemini integration is disabled.")
        return "Gemini AI responses are currently disabled."