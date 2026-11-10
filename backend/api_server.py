from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from backend.steam_data_convert import import_lib, import_game_achievements
from backend.steam_errors import SteamError, SteamErrorCode
from datetime import datetime, timezone


app = FastAPI()


@app.exception_handler(SteamError)
def steam_error_handler(request: Request, exc: SteamError):
    return JSONResponse(
        status_code=exc.code.status_code,
        content={"error": exc.code.name, "message": exc.code.message},
    )


@app.get("/")
def home():
    return {"message": "Game Backlog API Running"}


@app.get("/steam/library/{steam_id}")
def get_steam_library(steam_id: str):
    # games = import_lib(steam_id)

    # return {"steam_id": steam_id, "game_count": len(games), "games": games}

    games = import_lib(steam_id)
    warning_message = None

    for game in games:
        # parse through achievements.json (use load_achievement_dates())
        # make load_achievement_dates use app(id) to find fetched_date based on game
        # get current date
        # create if statement that checks if fetched_at > 24 hours compared to current date
        # make this function inside json_storage
        try:
            import_game_achievements(steam_id, game.app_id)

        except SteamError as error:
            if error.code == SteamErrorCode.ACHIEVEMENTS_UNAVAILABLE:
                warning_message = error.code.message
                break
            print(f"Could not import achievements for {game.name}: {error}")

    return {
        "warning": warning_message,
        "steam_id": steam_id,
        "game_count": len(games),
        "games": games,
    }


@app.get("/steam/library/{steam_id}/games/{game_id}")
def get_steam_game_achievements(steam_id: str, game_id: str):
    achievements = import_game_achievements(steam_id, game_id)
    return {
        "steam_id": steam_id,
        "game_id": game_id,
        "achievement_count": len(achievements),
        "achievements": achievements,
    }
