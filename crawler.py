import requests
from bs4 import BeautifulSoup
import re
"""
This module fetches the currently playing song information from the Radio Rock using Nytsoi.fi website.
"""
def get_radio_rock_now_playing():
    url = "https://nytsoi.fi/kanavat/radiorock/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/119.0.0.0 Safari/537.36"
    }

    try:
        resp = requests.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        return f"Error fetching page: {e}"

    # Parse with explicit UTF-8 encoding
    soup = BeautifulSoup(resp.content, "html.parser", from_encoding='utf-8')
    text = soup.get_text()

    # Regex to find the "Nyt soi: Artist – Song" pattern
    match = re.search(r"Nyt soi:\s*([^\n]+)", text)
    if match:
        now_playing = match.group(1).strip()
        return now_playing
    else:
        return "Could not find currently playing info."

# Example usage
if __name__ == "__main__":
    print("Currently playing on Radio Rock:", get_radio_rock_now_playing())