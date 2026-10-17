from fastapi import FastAPI
from backend.steam_data_convert import import_lib, import_game_achievements

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Game Backlog API Running"}


@app.get("/steam/library/{steam_id}")
def get_steam_library(steam_id: str):
    games = import_lib(steam_id)

    return {"steam_id": steam_id, "game_count": len(games), "games": games}


@app.get("/steam/library/{steam_id}/games/{game_id}")
def get_steam_game_achievements(steam_id: str, game_id: str):
    achievements = import_game_achievements(steam_id, game_id)
    return {
        "steam_id": steam_id,
        "game_id": game_id,
        "achievement_count": len(achievements),
        "achievements": achievements,
    }
