import json
from pathlib import Path
from backend.game_data import Achievement, Game
from datetime import datetime, timezone

DATA_DIR = Path("data")
LIBRARY_FILE = DATA_DIR / "library.json"
ACHIEVEMENTS_DIR = DATA_DIR / "achievements"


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

def achievements_file(game_id: int) -> Path:
    return ACHIEVEMENTS_DIR / f"{game_id}.json"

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
    file_path = achievements_file(game_id)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    achievement_data = []

    for achievement in achievements:
        achievement_data.append(achievement.model_dump())

    data = create_timestamp()
    data["achievements"] = achievement_data

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(f"Game Achievements Saved To {file_path}")
