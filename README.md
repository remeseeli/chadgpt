# ChadGPT

ChadGPT is a Telegram fitness and motivation bot built as a course project for *Fundamentals of Smart Systems at LUT University*. It provides motivational messages and Radio Rock now-playing lookups (with optional Spotify links), and includes standalone prototypes for Google Gemini AI and local JSON workout storage.

## Features

### Telegram Bot Commands

| Command | Description |
| :--- | :--- |
| `/motivate` | Sends a random gym/fitness motivational message. |
| `/radiorock` | Fetches the currently playing track on Radio Rock (via [nytsoi.fi](https://nytsoi.fi/kanavat/radiorock/)) and attaches a Spotify link if Spotify credentials are configured. |
| `/help` | Lists the available bot commands. |
| *Regular text* | Echoes the message back as a placeholder for future AI chat integration. |

### Standalone Modules (Work in Progress)

- **Gemini AI (`ai.py`)** — Standalone example script that queries Google's Gemini API (`gemini-2.5-flash-lite`) with basic rate-limit and error handling. Not yet wired into the Telegram bot.
- **Workout Storage (`storagemanager.py`)** — Local JSON storage manager (`users/<user_id>.json`) for user profiles, workout history (up to the 50 most recent entries), and compact AI prompt context. Not yet wired into the Telegram bot.

## Prerequisites

- **Python 3.10+**
- **Telegram Bot Token** — required to run the bot (create one via [@BotFather](https://t.me/BotFather))
- **Google AI Studio API Key** — required only for `ai.py` (get one from [Google AI Studio](https://aistudio.google.com/))
- **Spotify Client ID & Secret** — optional; enables Spotify track links for `/radiorock` (create an app in the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard))

## Setup

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
```

- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
- **Windows (CMD):**
  ```cmd
  .venv\Scripts\activate.bat
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and fill in your credentials:

```dotenv
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
GOOGLE_API_KEY=your-google-api-key
SPOTIFY_CLIENT_ID=your-spotify-client-id
SPOTIFY_CLIENT_SECRET=your-spotify-client-secret
```

| Variable | Required For | Notes |
| :--- | :--- | :--- |
| `TELEGRAM_BOT_TOKEN` | `main.py` | Required to start the Telegram bot. |
| `GOOGLE_API_KEY` | `ai.py` | Required only for the standalone Gemini example. |
| `SPOTIFY_CLIENT_ID` | `crawler.py` | Optional. Used with `SPOTIFY_CLIENT_SECRET` to find Spotify track links. |
| `SPOTIFY_CLIENT_SECRET` | `crawler.py` | Optional. Used with `SPOTIFY_CLIENT_ID` to find Spotify track links. |


## Usage

### Run the Telegram bot

```bash
python main.py
```

### Run standalone scripts

```bash
# Test the Google Gemini API integration
python ai.py

# Test the Radio Rock scraper and Spotify lookup
python crawler.py

# Run the local JSON workout storage demo (writes to users/12345.json)
python storagemanager.py
```

## Project Structure

| File | Description |
| :--- | :--- |
| `main.py` | Telegram bot entry point, configuration loader, and command/message handlers. |
| `motivation_quotes.py` | Collection of motivational quotes and `get_random_quote()` helper. |
| `crawler.py` | Radio Rock now-playing scraper and optional Spotify track search. |
| `ai.py` | Standalone Google Gemini API example script. |
| `storagemanager.py` | Local per-user JSON workout history and AI context builder. |
| `requirements.txt` | Python package dependencies. |
| `.env.example` | Template for required and optional environment variables. |
