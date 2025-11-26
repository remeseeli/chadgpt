from __future__ import annotations

import logging
import os
from dataclasses import dataclass

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
	Application,
	CommandHandler,
	ContextTypes,
	MessageHandler,
	filters,
)


logger = logging.getLogger(__name__)


@dataclass
class BotConfig:
	token: str


def load_config() -> BotConfig:
	load_dotenv()
	token = os.getenv("TELEGRAM_BOT_TOKEN")
	if not token:
		raise RuntimeError(
			"Missing TELEGRAM_BOT_TOKEN Set it in your .env file (you should know this by now)"
		)

	return BotConfig(token=token)


async def motivate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	# example command

	user_first_name = update.effective_user.first_name if update.effective_user else "there"
	await update.message.reply_text(
		f"Hey {user_first_name}! You got this."
		" The weights are not going to lift themselves!"
	)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	# help command

	await update.message.reply_text(
		"Available commands:\n"
		"/motivate - Get a motivational message\n"
		"/help - Show this help text"
	)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	# test message handler

	if not update.message:
		return

	incoming_text = update.message.text or ""
	await update.message.reply_text(f"You said: {incoming_text}\n(Replace with ChadGPT yapping)")


def build_application(config: BotConfig) -> Application:
	# create and configure shit

	application = Application.builder().token(config.token).build()
	application.add_handler(CommandHandler("motivate", motivate))
	application.add_handler(CommandHandler("help", help_command))
	application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

	return application


def main() -> None:
	# entery point

	logging.basicConfig(
		level=logging.INFO,
		format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
	)

	config = load_config()
	application = build_application(config)

	logger.info("Starting Telegram bot...")
	application.run_polling()


if __name__ == "__main__":
	main()
