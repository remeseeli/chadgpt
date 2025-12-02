import requests
from bs4 import BeautifulSoup
import re
import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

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
    
# Spotify integration
def search_spotify_track(song_info):
    """Search for a track on Spotify and return its URL."""
    try:
        client_id = os.getenv("SPOTIFY_CLIENT_ID")
        client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")
        
        if not client_id or not client_secret:
            print("DEBUG: Missing Spotify credentials")
            return None
        
        auth_manager = SpotifyClientCredentials(
            client_id=client_id,
            client_secret=client_secret
        )
        sp = spotipy.Spotify(auth_manager=auth_manager)
        
        # Clean up the song info - remove timestamps like (21.18)
        cleaned_info = re.sub(r'\s*\(\d{2}\.\d{2}\)\s*$', '', song_info)


        artist = None
        track = None
        
        for separator in ['–', '—', '-']:
            if separator in cleaned_info:
                parts = cleaned_info.split(separator, 1)
                if len(parts) == 2:
                    artist = parts[0].strip()
                    track = parts[1].strip()
                    print(f"DEBUG: Artist='{artist}', Track='{track}'")
                    break
        
        # Build a more specific search query
        if artist and track:
            # Search with artist and track specified
            query = f"artist:{artist} track:{track}"
        else:
            # Fallback to simple search
            query = cleaned_info
        
        results = sp.search(q=query, type='track', limit=1)
        
        if results['tracks']['items']:
            url = results['tracks']['items'][0]['external_urls']['spotify']
            return url
        
        return None
    except Exception as e:
        print(f"Error searching Spotify: {e}")
        return None

def get_music_from_spotify():
    """Get currently playing song with Spotify link if available."""
    song_info = get_radio_rock_now_playing()
    
    result = {
        'song': song_info,
        'spotify_url': None
    }
    
    if song_info and not song_info.startswith("Error") and not song_info.startswith("Could not"):
        result['spotify_url'] = search_spotify_track(song_info)
    
    return result

# Example usage
if __name__ == "__main__":
    print("Currently playing on Radio Rock:", get_radio_rock_now_playing())
    print("Spotify info:", get_music_from_spotify())