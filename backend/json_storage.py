import json
from pathlib import Path
from backend.game_data import Achievement, Game
from datetime import datetime, timezone

DATA_DIR = Path("data")
LIBRARY_FILE = DATA_DIR / "library.json"
ACHIEVEMENTS_FILE = DATA_DIR / "achievements.json"


# def file_name():
#     DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

#     if not DATA_FILE.exists():
#         return DATA_FILE

#     counter = 1

#     while True:
#         new_file = DATA_FILE.parent / f"games_{counter}.json"

#         if not new_file.exists():
#             return new_file

#         counter += 1


def create_timestamp():
    return {"fetched_at": datetime.now(timezone.utc).isoformat()}


# def achievements_file(game_id: int) -> Path:
#     return ACHIEVEMENTS_DIR / f"{game_id}.json"


def save_games(games: list[Game]):
    LIBRARY_FILE.parent.mkdir(parents=True, exist_ok=True)
    game_data = []

    for game in games:
        game_data.append(game.model_dump())

    data = create_timestamp()
    data["games"] = game_data

    with open(LIBRARY_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(f"Games Saved to {LIBRARY_FILE}")


def save_game_achievements(game_id: int, achievements: list[Achievement]):
    # file_path = achievements_file(game_id)
    # file_path.parent.mkdir(parents=True, exist_ok=True)

    ACHIEVEMENTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    achievement_data = []

    for achievement in achievements:
        achievement_data.append(achievement.model_dump())

    if ACHIEVEMENTS_FILE.exists():
        with open(ACHIEVEMENTS_FILE, "r", encoding="utf-8") as file:
            try:
                data = json.load(file)
            except json.JSONDecodeError:
                data = {}
    else:
        data = {}

    data[str(game_id)] = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "achievements": achievement_data,
    }

    # data = create_timestamp()
    # data["achievements"] = achievement_data

    print("Achievement path:", repr(str(ACHIEVEMENTS_FILE.resolve())))
    print("Exists:", ACHIEVEMENTS_FILE.exists())
    print("Is file:", ACHIEVEMENTS_FILE.is_file())
    print("Is directory:", ACHIEVEMENTS_FILE.is_dir())

    with open(ACHIEVEMENTS_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(f"Game Achievements Saved To {ACHIEVEMENTS_FILE}")


def load_library() -> list[Game]:
    """
    Load the saved library from library.json

    Reads the "games" list from the file and converts each entry
    into a Game object using the model_validate method.

    Returns:
        A list of Game objects. Returns an empty list
        if the file does not exist.
    """
    if not LIBRARY_FILE.exists():
        return []

    with open(LIBRARY_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    games_data = data.get("games", [])
    games = [Game.model_validate(game) for game in games_data]
    return games


def load_achievements() -> dict[int, list[Achievement]]:
    """
    Load all saved achievements from achievements.json

    Returns:
        A dict mapping game IDs to its list of Achievement objects.
        Returns an empty dict if the files does not exist.

        ex) `550`: [Achievement(api_name='ACH_WIN_ONE_GAME', achieved=1,
        unlock_time=1610000000, name='Winner', description='Win a game.')]
    """
    if not ACHIEVEMENTS_FILE.exists():
        return {}

    with open(ACHIEVEMENTS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return {
        game_id: [
            Achievement.model_validate(achievement)
            for achievement in entry.get("achievements", [])
        ]
        for game_id, entry in data.items()
    }

def load_achievement_dates(app_id):
    if not ACHIEVEMENTS_FILE.exists():
        return {}

    with open(ACHIEVEMENTS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return {
        game_id: [
            entry.get("fetched_at")
        ]
        for game_id, entry in data.items() if game_id == app_id
    }


def load_game_achievements(game_id: int) -> list[Achievement]:
    """
    Load the saved achievements for a specific game from achievements.json

    Args:
        game_id (int): The ID of the game to load achievements for.

    Returns:
        A list of Achievement objects for the specified game.
        Returns an empty list if the achievements_file does not exist.
    """
    return load_achievements().get(str(game_id), [])


if __name__ == "__main__":
    print(load_achievement_dates("550"))
    print("--------")
    print(datetime.now(timezone.utc).isoformat())
    dt1 = datetime.fromisoformat("2026-11-08T23:26:17.510851+00:00")
    print(dt1 - datetime.fromisoformat(datetime.now(timezone.utc).isoformat()))
    print(type(dt1 - datetime.fromisoformat(datetime.now(timezone.utc).isoformat())))



