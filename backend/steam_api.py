import os

import httpx
from dotenv import load_dotenv

load_dotenv()

STEAM_API_KEY = os.getenv('STEAM_API_KEY')

BASE_URL = 'https://api.steampowered.com'

def retrieve_owned_games(steam_id: str):
    url = f'{BASE_URL}/IPlayerService/GetOwnedGames/v1/'

    params = {

        'key': STEAM_API_KEY,
        'steamid': steam_id,
        'include_appinfo': True,
        'include_played_free_games': True,
        'format': 'json'
    }
    try:
        respone = httpx.get(url, params = params, timeout = 20)

        respone.raise_for_status()

        return respone.json()
    except httpx.HTTPError as error:
        print(f'SteamAPI Request Failed: {error}')