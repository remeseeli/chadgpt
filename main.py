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
from motivation_quotes import get_random_quote

from dotenv import load_dotenv
from telegram import BotCommand
from telegram import Update
from telegram.ext import (
	Application,
	CommandHandler,
	ContextTypes,
	MessageHandler,
	filters,
)

from crawler import get_radio_rock_now_playing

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
	await update.message.reply_text(
		random_quote =  f"Hey{user_first_name}! "+get_random_quote()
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
		"/help - Show this help text"
	)


async def radiorock_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	"""Handle the /radiorock command to fetch currently playing song.
	
	This async handler responds to the /radiorock command by calling the
	crawler function to fetch the currently playing song on Radio Rock
	from the Nytsoi.fi website.
	
	Args:
	    update (Update): Incoming update from Telegram containing message data
	    context (ContextTypes.DEFAULT_TYPE): Bot context for callback functions
	    
	Returns:
	    None: This is an async handler that sends a reply but doesn't return a value
	    
	Example:
	    User sends: /radiorock
	    Bot replies: "🎵 Now playing on Radio Rock: Artist – Song"
	"""
	user_first_name = update.effective_user.first_name if update.effective_user else "Unknown"
	user_id = update.effective_user.id if update.effective_user else "Unknown"
	
	# Log the incoming command
	logger.info(f"Command /radiorock received from user {user_first_name} (ID: {user_id})")
	
	# Fetch the currently playing song from Radio Rock
	now_playing = get_radio_rock_now_playing()
	
	# Send the result back to the user
	await update.message.reply_text(f"🎵 Now playing on Radio Rock:\n{now_playing}")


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
	
	# Echo back the message with placeholder for future AI integration
	await update.message.reply_text(f"You said: {incoming_text}\n(Replace with ChadGPT yapping)")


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
	
	# Register command handlers for specific bot commands
	application.add_handler(CommandHandler("motivate", motivate))
	application.add_handler(CommandHandler("radiorock", radiorock_command))
	application.add_handler(CommandHandler("help", help_command))
	
	# Register message handler for all text messages that aren't commands
	# The filter (filters.TEXT & ~filters.COMMAND) ensures only regular text is processed
	application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

	return application


#bot command -- Menu

async def set_bot_commands(application):
    commands = [
        BotCommand("motivate", "Motivation"),
        BotCommand("radiorock", "Radiorock"),
        BotCommand("logworkout", "Log a workout")
		BotCommand("viewworkouts", "Show log")
		BotCommand("Help", "Help")
    ]

    await application.bot.set_my_commands(commands)


async def main() -> None:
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

	#Menu
	await set_bot_commands(application)

	# Log startup and begin polling for updates from Telegram
	logger.info("Starting Telegram bot...")
	application.run_polling()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())