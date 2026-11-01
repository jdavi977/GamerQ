from backend.steam_api import retrieve_owned_games, retrieve_game_achievements
from backend.game_data import Game, Achievement
from backend.json_storage import save_games, save_game_achievements
from backend.completion_classifer import process_game_completion, save_completion_result


def import_lib(steam_id: str):
    data = retrieve_owned_games(steam_id)

    lib_games = data.get("response", {}).get("games", [])

    games = []

    for x in lib_games:
        game = Game(
            app_id=x["appid"],
            name=x.get("name", "Unknown Game"),
            platform="steam",
            playtime=x.get("playtime_forever", 0),
            icon_url=x.get("img_icon_url"),
        )

        games.append(game)

    save_games(games)

    return games


def import_game_achievements(steam_id: str, game_id: int):
    data = retrieve_game_achievements(steam_id, game_id)
    game_achievements = data.get("playerstats", {}).get("achievements", [])
    achivements = []

    for x in game_achievements:
        achievement = Achievement(
            api_name=x.get("apiname"),
            achieved=x.get("achieved", False),
            unlock_time=x.get("unlocktime", 0),
            name=x.get("name"),
            description=x.get("description"),
        )

        achivements.append(achievement)

    save_game_achievements(game_id, achivements)

    results = process_game_completion(game_id, achivements)

    save_completion_result(results)
    return achivements
