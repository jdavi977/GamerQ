import os

import httpx
from dotenv import load_dotenv

load_dotenv()

STEAM_API_KEY = os.getenv("STEAM_API_KEY")

BASE_URL = "https://api.steampowered.com"


def retrieve_owned_games(steam_id: str):
    url = f"{BASE_URL}/IPlayerService/GetOwnedGames/v1/"

    params = {
        "key": STEAM_API_KEY,
        "steamid": steam_id,
        "include_appinfo": True,
        "include_played_free_games": True,
        "format": "json",
    }
    try:
        respone = httpx.get(url, params=params, timeout=20)

        respone.raise_for_status()

        return respone.json()
    except httpx.HTTPStatusError as error:
        print(f"SteamAPI Request Failed: {error.response.status_code}")
    except httpx.RequestError as error:
        print(f"SteamAPI Request Failed: {type(error).__name__}")



def retrieve_game_achievements(steam_id: str, game_id: str):
    url = f"{BASE_URL}/ISteamUserStats/GetPlayerAchievements/v0001/"

    params = {
        "key": STEAM_API_KEY,
        "steamid": steam_id,
        "appid": game_id,
        "l": "en",
        "format": "json",
    }
    try:
        response = httpx.get(url, params=params, timeout=20)

        response.raise_for_status()

        return response.json()
    except httpx.HTTPStatusError as error:
        print(f"SteamAPI Request Failed: {error.response.status_code}")
    except httpx.RequestError as error:
        print(f"SteamAPI Request Failed: {type(error).__name__}")

