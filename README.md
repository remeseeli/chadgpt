# ChadGPT

ChadGPT is a course project that explores a Telegram fitness and motivation bot. The current codebase includes motivational messages, a Radio Rock now-playing lookup, a standalone Gemini API example, and a local JSON storage module for workout data.

## Features

- `/motivate` sends a random motivational message.
- `/radiorock` fetches the currently playing Radio Rock track and searches Spotify for a matching track link when Spotify credentials are configured.
- `/help` lists the bot's available commands.
- Regular text messages receive an echo response as a placeholder for future AI integration.
- `ai.py` demonstrates a standalone request to the Gemini API.
- `storagemanager.py` provides local JSON storage for workout history and AI context; it is not connected to the Telegram bot.

## Requirements
- Python
- A Telegram bot token to run the bot
- A Google AI Studio API key to run the Gemini example
- Spotify client credentials for Spotify track links; this integration is optional
## Setup
Create and activate a virtual environment, then install the dependencies:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
On Windows, activate the environment with `.venv\Scripts\activate`.
Copy `.env.example` to `.env` and replace the placeholders:
```dotenv
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
GOOGLE_API_KEY=your-google-api-key
SPOTIFY_CLIENT_ID=your-spotify-client-id
SPOTIFY_CLIENT_SECRET=your-spotify-client-secret
```
Only the Telegram token is required by the bot. The Google API key is used by `ai.py`, and the Spotify credentials enable Spotify track searches. Keep `.env` private; it is excluded from Git.
## Running
The bot entry point is `main.py`, and the standalone Gemini example is `ai.py`:
```bash
python main.py
python ai.py
```

## Project files
- `main.py` — Telegram bot setup and command handlers
- `motivation_quotes.py` — motivational message collection
- `crawler.py` — Radio Rock lookup and optional Spotify search
- `ai.py` — standalone Gemini API example
- `storagemanager.py` — local JSON workout storage
- `requirements.txt` — Python dependencies
