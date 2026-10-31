from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from backend.steam_data_convert import import_lib, import_game_achievements
from backend.steam_errors import SteamError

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

    for game in games:
        try:
            import_game_achievements(
                steam_id,
                game.app_id
            )

        except SteamError as error:
            print(
                f"Could not import achievements for "
                f"{game.name}: {error}"
            )

    return {
        "steam_id": steam_id,
        "game_count": len(games),
        "games": games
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
