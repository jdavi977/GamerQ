import httpx
from backend.steam_api import retrieve_owned_games, retrieve_game_achievements
from backend.game_data import Game, Achievement
from backend.json_storage import save_games, save_game_achievements
from backend.completion_classifier import (
    process_game_completion,
    save_completion_result,
)


def import_lib(steam_id: str):
    data = retrieve_owned_games(steam_id)

    lib_games = data.get("response", {}).get("games", [])

    games = []
    store_rate_limited = False

    for x in lib_games:
        details = {}

        if not store_rate_limited:
            details = retrieve_game_details(x["appid"])

            if details is None:
                store_rate_limited = True
                details = {}

        # get genres
        genres = [
            genre["description"]
            for genre in details.get("genres", [])
            if "description" in genre
        ]

        game = Game(
            app_id=x["appid"],
            name=x.get("name", "Unknown Game"),
            platform="steam",
            playtime=x.get("playtime_forever", 0),
            icon_url=x.get("img_icon_url"),
            description=details.get("short_description"),
            cover_url=details.get("header_image"),
            last_played=x.get("rtime_last_played"),
            genres=genres,
        )

        games.append(game)

    save_games(games)

    return games


def retrieve_game_details(app_id: int):
    url = "https://store.steampowered.com/api/appdetails"

    params = {"appids": app_id}

    try:
        response = httpx.get(url, params=params, timeout=20)
        response.raise_for_status()

        data = response.json()

        return data.get(str(app_id), {}).get("data") or {}

    except httpx.HTTPStatusError as e:
        if e.response.status_code == 429:
            print("Steam rate limit reached!")
            return None

        print(f"Steam Store HTTP error: {e}")

    except (httpx.RequestError, ValueError) as e:
        print(f"Failed to retrieve game details: {e}")

    return {}


def import_game_achievements(steam_id: str, game_id: int):
    data = retrieve_game_achievements(steam_id, game_id)
    game_achievements = data.get("playerstats", {}).get("achievements", [])
    achievements = []

    for x in game_achievements:
        achievement = Achievement(
            api_name=x.get("apiname"),
            achieved=x.get("achieved", False),
            unlock_time=x.get("unlocktime", 0),
            name=x.get("name"),
            description=x.get("description"),
        )

        achievements.append(achievement)

    save_game_achievements(game_id, achievements)

    results = process_game_completion(game_id, achievements)

    save_completion_result(results)
    return achievements
