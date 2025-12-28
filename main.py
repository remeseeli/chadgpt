"""Telegram Bot for Smart Systems Project.

This module implements a Telegram bot that provides motivational messages
and handles user interactions. The bot uses the python-telegram-bot library
and is configured through environment variables.

Environment Variables:
    TELEGRAM_BOT_TOKEN: The bot token obtained from BotFather on Telegram

Example:
    To run the bot:
        $ python main.py

Attributes:
    logger (Logger): Module-level logger for tracking bot operations
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from bridge import get_reply
from motivation_quotes import get_random_quote

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
	Application,
	CommandHandler,
	ContextTypes,
	MessageHandler,
	filters,
)

from crawler import get_music_from_spotify
from storagemanager import StorageManager

# Initialize module-level logger for tracking bot operations and debugging
logger = logging.getLogger(__name__)


@dataclass
class BotConfig:
	"""Configuration container for Telegram bot settings.
	
	This dataclass stores the essential configuration needed to run the bot.
	Using a dataclass provides type hints and immutability for config values.
	
	Attributes:
	    token (str): The Telegram bot token for authentication with Telegram API
	"""
	token: str


def load_config() -> BotConfig:
	"""Load and validate bot configuration from environment variables.
	
	This function loads environment variables from a .env file (if present)
	and retrieves the Telegram bot token. It validates that the token exists
	before returning the configuration.
	
	Returns:
	    BotConfig: A configuration object containing the bot token
	    
	Raises:
	    RuntimeError: If TELEGRAM_BOT_TOKEN is not set in environment
	    
	Note:
	    The .env file should be in the project root directory and contain:
	    TELEGRAM_BOT_TOKEN=your_token_here
	"""
	# Load environment variables from .env file into os.environ
	load_dotenv()
	
	# Retrieve the bot token from environment variables
	token = os.getenv("TELEGRAM_BOT_TOKEN")
	
	# Validate that the token exists - fail fast if configuration is invalid
	if not token:
		raise RuntimeError(
			"Missing TELEGRAM_BOT_TOKEN Set it in your .env file (you should know this by now)"
		)

	return BotConfig(token=token)


async def motivate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	"""Handle the /motivate command to send motivational messages.
	
	This async handler responds to the /motivate command by sending a
	personalized motivational message to the user. It extracts the user's
	first name from the update and includes it in the response.
	
	Args:
	    update (Update): Incoming update from Telegram containing message data
	    context (ContextTypes.DEFAULT_TYPE): Bot context for callback functions
	    
	Returns:
	    None: This is an async handler that sends a reply but doesn't return a value
	    
	Example:
	    User sends: /motivate
	    Bot replies: "Hey John! You got this. The weights are not going to lift themselves!"
	"""
	# Extract user's first name from the update, fallback to "there" if unavailable
	user_first_name = update.effective_user.first_name if update.effective_user else "there"
	user_id = update.effective_user.id if update.effective_user else "Unknown"
	
	# Log the incoming command
	logger.info(f"Command /motivate received from user {user_first_name} (ID: {user_id})")
	
	# Send personalized motivational message back to the user
	random_quote = f"Hey {user_first_name}! " + get_random_quote()
	await update.message.reply_text(random_quote)

async def log_workout(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	"""Handle the /logworkout command to record workout sessions.
	
	This async handler allows users to log their workout by providing details
	after the command. The workout data is stored in a per-user JSON file.
	
	Args:
	    update (Update): Incoming update from Telegram containing message data
	    context (ContextTypes.DEFAULT_TYPE): Bot context containing storage manager
	    
	Returns:
	    None: This is an async handler that sends a reply but doesn't return a value
	    
	Example:
	    User sends: /logworkout Bench press 80kg x 5, squats 100kg x 8
	    Bot logs the workout and confirms
	"""
	# Validate that the update contains a message
	if not update.message:
		return
	
	user_id = update.effective_user.id if update.effective_user else None
	user_first_name = update.effective_user.first_name if update.effective_user else "Unknown"
	
	if not user_id:
		await update.message.reply_text("Unable to identify user. Please try again.")
		return
	
	# Extract workout details from the message (everything after /logworkout)
	workout_text = " ".join(context.args) if context.args else ""
	
	if not workout_text:
		await update.message.reply_text(
			"Please provide workout details after the command.\n"
			"Example: /logworkout Bench press 80kg x 5, squats 100kg x 8"
		)
		return
	
	# Log the command
	logger.info(f"Command /logworkout received from user {user_first_name} (ID: {user_id}): {workout_text}")
	
	# Get storage manager from context
	storage_manager: StorageManager = context.bot_data.get("storage_manager")
	
	if not storage_manager:
		await update.message.reply_text("Storage system unavailable. Please try again later.")
		logger.error("StorageManager not found in bot_data")
		return
	
	# Log the workout with a simple summary structure
	workout_summary = {
		"type": "General",
		"user_input": workout_text
	}
	
	storage_manager.log_workout(user_id, workout_summary, workout_text)
	
	# Confirm to the user
	await update.message.reply_text(
		f"Workout logged successfully! Keep crushing it, {user_first_name}!"
	)


async def view_workouts(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	"""Handle the /viewworkouts command to display workout history.
	
	This async handler retrieves and displays the user's recent workout history
	from their JSON file.
	
	Args:
	    update (Update): Incoming update from Telegram containing message data
	    context (ContextTypes.DEFAULT_TYPE): Bot context containing storage manager
	    
	Returns:
	    None: This is an async handler that sends a reply but doesn't return a value
	    
	Example:
	    User sends: /viewworkouts
	    Bot displays the last 5 workouts with dates
	"""
	# Validate that the update contains a message
	if not update.message:
		return
	
	user_id = update.effective_user.id if update.effective_user else None
	user_first_name = update.effective_user.first_name if update.effective_user else "Unknown"
	
	if not user_id:
		await update.message.reply_text("Unable to identify user. Please try again.")
		return
	
	# Log the command
	logger.info(f"Command /viewworkouts received from user {user_first_name} (ID: {user_id})")
	
	# Get storage manager from context
	storage_manager: StorageManager = context.bot_data.get("storage_manager")
	
	if not storage_manager:
		await update.message.reply_text("Storage system unavailable. Please try again later.")
		logger.error("StorageManager not found in bot_data")
		return
	
	# Load user data
	user_data = storage_manager.load_user(user_id)
	workouts = user_data.get("workouts", [])
	
	if not workouts:
		await update.message.reply_text(
			"You haven't logged any workouts yet. Use /logworkout to start tracking!"
		)
		return
	
	# Format the workout history (show last 5)
	response = f"Your Recent Workouts:\n\n"
	for i, workout in enumerate(workouts[:5], 1):
		date_str = workout['date'].split('T')[0]  # Extract date part
		time_str = workout['date'].split('T')[1].split('.')[0]  # Extract time part
		raw_input = workout.get('raw_input', 'No details')
		response += f"{i}. {date_str} at {time_str}\n   {raw_input}\n\n"
	
	if len(workouts) > 5:
		response += f"...and {len(workouts) - 5} more workouts in your history."
	
	await update.message.reply_text(response)

async def clear_chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	"""Handle the /clearchat command to reset conversation history.
	
	This async handler clears the conversation history for the user,
	allowing them to start a fresh conversation with the AI.
	
	Args:
	    update (Update): Incoming update from Telegram containing message data
	    context (ContextTypes.DEFAULT_TYPE): Bot context for callback functions
	    
	Returns:
	    None: This is an async handler that sends a reply but doesn't return a value
	"""
	user_id = update.effective_user.id if update.effective_user else None
	user_first_name = update.effective_user.first_name if update.effective_user else "Unknown"
	
	if not user_id:
		await update.message.reply_text("Unable to identify user.")
		return
	
	# Log the command
	logger.info(f"Command /clearchat received from user {user_first_name} (ID: {user_id})")
	
	# Clear conversation history for this user
	conversation_histories = context.bot_data.get("conversation_histories", {})
	if user_id in conversation_histories:
		conversation_histories[user_id] = []
		await update.message.reply_text(
			f"Chat history cleared, {user_first_name}! Let's start fresh. 💪"
		)
	else:
		await update.message.reply_text(
			"Your chat history was already empty. Let's start chatting!"
		)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	"""Handle the /help command to display available bot commands.
	
	This async handler responds to the /help command by sending a formatted
	list of all available commands and their descriptions. This helps users
	discover the bot's functionality.
	
	Args:
	    update (Update): Incoming update from Telegram containing message data
	    context (ContextTypes.DEFAULT_TYPE): Bot context for callback functions
	    
	Returns:
	    None: This is an async handler that sends a reply but doesn't return a value
	    
	Example:
	    User sends: /help
	    Bot replies with a list of available commands and their descriptions
	"""
	user_first_name = update.effective_user.first_name if update.effective_user else "Unknown"
	user_id = update.effective_user.id if update.effective_user else "Unknown"
	
	# Log the incoming command
	logger.info(f"Command /help received from user {user_first_name} (ID: {user_id})")
	
	# Send formatted help text listing all available commands
	await update.message.reply_text(
		"Available commands:\n"
		"/motivate - Get a motivational message\n"
		"/radiorock - Get currently playing song on Radio Rock\n"
		"/logworkout + workout details - Log your workout session\n"
		"/viewworkouts - View your workout history\n"
		"/clearchat - Clear your conversation history with ChadGPT\n"
		"/help - Show this help text"
	)


#Get currently playing song from Radio Rock and Spotify link
async def radiorock_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /radiorock command to fetch currently playing song."""
    user_first_name = update.effective_user.first_name if update.effective_user else "Unknown"
    user_id = update.effective_user.id if update.effective_user else "Unknown"
    
    logger.info(f"Command /radiorock received from user {user_first_name} (ID: {user_id})")
    
    # Get song info with Spotify link
    result = get_music_from_spotify()
    
    # Build message
    message = f"🎵 Now playing on Radio Rock:\n{result['song']}"
    
    if result['spotify_url']:
        message += f"\n\n🎧 Listen on Spotify: {result['spotify_url']}"
    
    await update.message.reply_text(message)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	"""Handle regular text messages (non-command messages).
	
	This async handler processes all text messages that are not commands
	(don't start with /). Currently echoes back the user's message with a
	placeholder for future AI integration.
	
	Args:
	    update (Update): Incoming update from Telegram containing message data
	    context (ContextTypes.DEFAULT_TYPE): Bot context for callback functions
	    
	Returns:
	    None: This is an async handler that sends a reply but doesn't return a value
	    
	Note:
	    This is a placeholder implementation. The comment indicates this should
	    be replaced with ChadGPT (likely an AI response system) in the future.
	    
	Example:
	    User sends: "Hello bot"
	    Bot replies: "You said: Hello bot\n(Replace with ChadGPT yapping)"
	"""
	# Validate that the update contains a message
	if not update.message:
		return

	# Extract message text, default to empty string if None
	incoming_text = update.message.text or ""
	user_first_name = update.effective_user.first_name if update.effective_user else "Unknown"
	user_id = update.effective_user.id if update.effective_user else "Unknown"
	
	# Log the incoming message
	logger.info(f"Message received from user {user_first_name} (ID: {user_id}): {incoming_text}")
	
	# Get conversation histories from bot_data
	conversation_histories = context.bot_data.get("conversation_histories", {})
	
	# Get AI response with conversation history
	await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')
	response = await get_reply(incoming_text, user_id, conversation_histories)
	await update.message.reply_text(response)


def build_application(config: BotConfig) -> Application:
	"""Create and configure the Telegram bot application with handlers.
	
	This function builds the telegram bot application using the builder pattern
	and registers all command handlers and message handlers. The order of
	handler registration matters - more specific handlers should be added first.
	
	Args:
	    config (BotConfig): Configuration object containing the bot token
	    
	Returns:
	    Application: Configured Telegram bot application ready to run
	    
	Handler Registration Order:
	    1. /motivate command handler
	    2. /help command handler
	    3. General text message handler (for non-command messages)
	    
	Note:
	    The message handler uses filters to only process TEXT messages that
	    are NOT commands (don't start with /), preventing overlap with
	    command handlers.
	"""
	# Build the application using the builder pattern with the bot token
	application = Application.builder().token(config.token).build()
	
	# Initialize storage manager and add to bot_data for access in handlers
	storage_manager = StorageManager(data_dir="workout_data")
	application.bot_data["storage_manager"] = storage_manager
	
	# Initialize conversation histories dictionary for Gemini memory
	application.bot_data["conversation_histories"] = {}
	
	# Register command handlers for specific bot commands
	application.add_handler(CommandHandler("motivate", motivate))
	application.add_handler(CommandHandler("radiorock", radiorock_command))
	application.add_handler(CommandHandler("logworkout", log_workout))
	application.add_handler(CommandHandler("viewworkouts", view_workouts))
	application.add_handler(CommandHandler("clearchat", clear_chat))
	application.add_handler(CommandHandler("help", help_command))
	
	# Register message handler for all text messages that aren't commands
	# The filter (filters.TEXT & ~filters.COMMAND) ensures only regular text is processed
	application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

	return application


def main() -> None:
	"""Main entry point for the Telegram bot application.
	
	This function orchestrates the bot startup process:
	    1. Configures logging for debugging and monitoring
	    2. Loads configuration from environment variables
	    3. Builds the bot application with all handlers
	    4. Starts the bot in polling mode to receive updates
	    
	The bot runs indefinitely until interrupted (Ctrl+C) or an error occurs.
	Polling mode means the bot continuously checks for new messages from
	Telegram's servers.
	
	Raises:
	    RuntimeError: If configuration is invalid (missing token)
	    
	Note:
	    The bot runs in polling mode rather than webhook mode, which is
	    simpler for development but less efficient for production at scale.
	"""
	# Configure logging format and level for the entire application
	# INFO level provides good balance between verbosity and useful information
	logging.basicConfig(
		level=logging.INFO,
		format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
	)

	# Load bot configuration from environment variables
	config = load_config()
	
	# Build the bot application with all registered handlers
	application = build_application(config)

	# Log startup and begin polling for updates from Telegram
	logger.info("Starting Telegram bot...")
	application.run_polling()


if __name__ == "__main__":
	main()
