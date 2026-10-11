import json
from pathlib import Path
from backend.game_data import Achievement, Game

DATA_FILE = Path("data/games.json")


def file_name():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not DATA_FILE.exists():
        return DATA_FILE

    counter = 1

    while True:
        new_file = DATA_FILE.parent / f"games_{counter}.json"

        if not new_file.exists():
            return new_file

        counter += 1


def save_games(games: list[Game]):
    file_path = file_name()
    game_data = []

    for game in games:
        game_data.append(game.model_dump())

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(game_data, file, indent=4)

    print(f"Games Saved To {file_path}")


def save_game_achievements(achievements: list[Achievement]):
    file_path = file_name()
    achievement_data = []

    for achievement in achievements:
        achievement_data.append(achievement.model_dump())

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(achievement_data, file, indent=4)

    print(f"Game Achievements Saved To {file_path}")
