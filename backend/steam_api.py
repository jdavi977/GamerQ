import os

import httpx
from dotenv import load_dotenv

from backend.steam_errors import SteamError, SteamErrorCode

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
        response = httpx.get(url, params=params, timeout=20)

        response.raise_for_status()
    except httpx.HTTPStatusError as error:
        print(f"SteamAPI Request Failed: {error.response.status_code}")
        if error.response.status_code == 400:
            raise SteamError(
                SteamErrorCode.INVALID_STEAM_ID, steam_id
            ) from error
        raise SteamError(SteamErrorCode.REQUEST_FAILED, steam_id) from error
    except httpx.RequestError as error:
        print(f"SteamAPI Request Failed: {type(error).__name__}")
        raise SteamError(SteamErrorCode.REQUEST_FAILED, steam_id) from error

    data = response.json()
    # Private profiles return 200 with an empty "response" object
    if not data.get("response", {}).get("games"):
        raise SteamError(SteamErrorCode.LIBRARY_UNAVAILABLE, steam_id)
    return data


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

    except httpx.HTTPStatusError as error:
        print(f"SteamAPI Request Failed: {error.response.status_code}")
        if error.response.status_code == 400:
            if "requested app has no status" in error.response.text.lower():
                print(f"No Achievment Stats Available For Game {game_id}")
                return {"playerstats": {"achievements": []}}
            raise SteamError(
                SteamErrorCode.INVALID_STEAM_ID, steam_id
            ) from error
        # Private profiles and private "Game details" both return 403
        if error.response.status_code == 403:
            raise SteamError(
                SteamErrorCode.ACHIEVEMENTS_UNAVAILABLE, steam_id
            ) from error
        raise SteamError(SteamErrorCode.REQUEST_FAILED, steam_id) from error
    except httpx.RequestError as error:
        print(f"SteamAPI Request Failed: {type(error).__name__}")
        raise SteamError(SteamErrorCode.REQUEST_FAILED, steam_id) from error

    return response.json()
